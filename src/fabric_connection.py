"""
Microsoft Fabric SQL connection handler
"""
import pyodbc
import pandas as pd
from typing import Optional
from config import config


class FabricConnection:
    """Handle connections to Microsoft Fabric SQL Endpoint"""
    
    def __init__(self):
        self.connection_string = self._build_connection_string()
        self.conn = None
    
    def _build_connection_string(self) -> str:
        """Build ODBC connection string for Fabric"""
        return (
            f"Driver={{ODBC Driver 18 for SQL Server}};"
            f"Server={config.FABRIC_SERVER};"
            f"Database={config.FABRIC_DATABASE};"
            f"Authentication=ActiveDirectoryInteractive;"
            f"Encrypt=yes;"
            f"TrustServerCertificate=no;"
        )
    
    def connect(self):
        """Establish connection to Fabric"""
        if self.conn:
            return self.conn
        
        try:
            print("🔌 Connecting to Fabric SQL Endpoint...")
            self.conn = pyodbc.connect(self.connection_string)
            print("✅ Connected to Fabric")
            return self.conn
        except pyodbc.Error as e:
            print(f"❌ Connection failed: {e}")
            print("\n💡 Troubleshooting:")
            print("1. Ensure ODBC Driver 18 is installed")
            print("2. Check Fabric workspace access")
            print("3. Verify server and database names in .env")
            raise
    
    def execute_query(self, query: str, params: Optional[tuple] = None) -> pd.DataFrame:
        """Execute SQL query and return DataFrame"""
        if not self.conn:
            self.connect()
        
        try:
            if params:
                return pd.read_sql(query, self.conn, params=params)
            return pd.read_sql(query, self.conn)
        except Exception as e:
            print(f"❌ Query failed: {e}")
            print(f"Query: {query[:200]}...")
            raise
    
    def execute_command(self, command: str, params: Optional[tuple] = None) -> int:
        """Execute SQL command (INSERT, UPDATE, DELETE) and return rows affected"""
        if not self.conn:
            self.connect()
        
        try:
            cursor = self.conn.cursor()
            if params:
                cursor.execute(command, params)
            else:
                cursor.execute(command)
            self.conn.commit()
            rows_affected = cursor.rowcount
            cursor.close()
            return rows_affected
        except Exception as e:
            print(f"❌ Command failed: {e}")
            print(f"Command: {command[:200]}...")
            if self.conn:
                self.conn.rollback()
            raise
    
    def write_dataframe(
        self, 
        df: pd.DataFrame, 
        table_name: str, 
        schema: str = "dbo",
        if_exists: str = "append"
    ):
        """
        Write DataFrame to Fabric table using SQLAlchemy
        
        Args:
            df: DataFrame to write
            table_name: Name of the table
            schema: Schema name (default: dbo)
            if_exists: 'append', 'replace', or 'fail'
        """
        if not self.conn:
            self.connect()
        
        from sqlalchemy import create_engine, event
        from sqlalchemy.engine import URL
        
        try:
            # Create SQLAlchemy connection URL
            connection_url = URL.create(
                "mssql+pyodbc",
                query={
                    "odbc_connect": self.connection_string
                }
            )
            
            # Create engine
            engine = create_engine(connection_url, fast_executemany=True)
            
            # Write DataFrame
            print(f"Writing {len(df)} rows to [{schema}].[{table_name}]...")
            
            df.to_sql(
                name=table_name,
                con=engine,
                schema=schema,
                if_exists=if_exists,
                index=False,
                method='multi',
                chunksize=1000
            )
            
            print(f"✅ Wrote {len(df)} rows to [{schema}].[{table_name}]")
            
            engine.dispose()
            
        except Exception as e:
            print(f"❌ Write failed: {e}")
            raise
    
    def table_exists(self, table_name: str, schema: str = "lh_silver") -> bool:
        """Check if table exists"""
        query = """
        SELECT COUNT(*) as cnt
        FROM INFORMATION_SCHEMA.TABLES
        WHERE TABLE_SCHEMA = ? AND TABLE_NAME = ?
        """
        
        try:
            result = self.execute_query(query, (schema, table_name))
            return result.iloc[0]['cnt'] > 0
        except:
            return False
    
    def close(self):
        """Close connection"""
        if self.conn:
            self.conn.close()
            self.conn = None
            print("🔌 Fabric connection closed")
    
    def __enter__(self):
        """Context manager entry"""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()
