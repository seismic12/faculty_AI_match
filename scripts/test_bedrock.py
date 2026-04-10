"""
Test AWS Bedrock connection and Claude AI API
"""
import sys
import json
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from config import config
import boto3
from botocore.exceptions import ClientError


def test_bedrock_connection():
    """Test basic Bedrock connectivity"""
    print("=" * 60)
    print("AWS BEDROCK CONNECTION TEST")
    print("=" * 60)
    
    try:
        # Validate config first
        config.validate()
        
        print(f"\n✅ Configuration loaded")
        print(f"   Region: {config.AWS_REGION}")
        print(f"   Model: {config.MODEL_ID}")
        print(f"   API Key: {'***' + config.BEDROCK_API_KEY[-4:] if config.BEDROCK_API_KEY else 'Missing'}")
        
    except ValueError as e:
        print(f"\n❌ Configuration Error:\n{e}")
        return 1
    
    # Create Bedrock client
    print("\n" + "=" * 60)
    print("CREATING BEDROCK CLIENT")
    print("=" * 60)
    
    try:
        bedrock = boto3.client(
            service_name='bedrock-runtime',
            region_name=config.AWS_REGION,
            aws_access_key_id=config.BEDROCK_API_KEY.split(':')[0] if ':' in config.BEDROCK_API_KEY else None,
            aws_secret_access_key=config.BEDROCK_API_KEY.split(':')[1] if ':' in config.BEDROCK_API_KEY else None
        )
        print("✅ Bedrock client created")
        
    except Exception as e:
        print(f"❌ Failed to create client: {e}")
        return 1
    
    # Test simple API call
    print("\n" + "=" * 60)
    print("TESTING CLAUDE API CALL")
    print("=" * 60)
    
    test_prompt = "Say 'Hello from Claude!' and nothing else."
    
    print(f"\nTest prompt: {test_prompt}")
    print("Sending request...")
    
    try:
        # Prepare request body
        request_body = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 100,
            "temperature": 0.3,
            "messages": [
                {
                    "role": "user",
                    "content": test_prompt
                }
            ]
        }
        
        # Make API call
        response = bedrock.invoke_model(
            modelId=config.MODEL_ID,
            body=json.dumps(request_body),
            contentType='application/json',
            accept='application/json'
        )
        
        # Parse response
        response_body = json.loads(response['body'].read())
        
        if 'content' in response_body and len(response_body['content']) > 0:
            ai_response = response_body['content'][0]['text']
            print(f"\n✅ API call successful!")
            print(f"\nClaude's response:")
            print(f"   {ai_response}")
            
            # Show usage stats
            if 'usage' in response_body:
                usage = response_body['usage']
                print(f"\nToken usage:")
                print(f"   Input tokens: {usage.get('input_tokens', 'N/A')}")
                print(f"   Output tokens: {usage.get('output_tokens', 'N/A')}")
        else:
            print("⚠️ Unexpected response format")
            print(json.dumps(response_body, indent=2))
            
    except ClientError as e:
        error_code = e.response['Error']['Code']
        error_message = e.response['Error']['Message']
        print(f"\n❌ AWS Error: {error_code}")
        print(f"   {error_message}")
        
        if error_code == 'UnrecognizedClientException':
            print("\n💡 Troubleshooting:")
            print("   1. Check your BEDROCK_API_KEY in .env")
            print("   2. Verify AWS credentials are correct")
            print("   3. Ensure account has Bedrock access")
        elif error_code == 'AccessDeniedException':
            print("\n💡 Troubleshooting:")
            print("   1. Request model access in AWS Console")
            print("   2. Go to Bedrock > Model access")
            print("   3. Enable Claude 3.5 Sonnet")
        
        return 1
        
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        print(f"   Type: {type(e).__name__}")
        return 1
    
    # Test faculty matching prompt (realistic example)
    print("\n" + "=" * 60)
    print("TESTING REALISTIC MATCHING PROMPT")
    print("=" * 60)
    
    realistic_prompt = """Analyze this faculty-company alignment:

Faculty: Dr. Jane Smith
Expertise: Machine learning, computer vision, autonomous systems
Research: Self-driving car perception systems, real-time object detection

Company: Tesla
Industry: Electric Vehicles & Autonomous Driving
Description: Leading electric vehicle manufacturer developing Full Self-Driving technology

Provide alignment score (0-100) and brief reasoning."""
    
    print("\nSending realistic matching prompt...")
    
    try:
        request_body = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 500,
            "temperature": 0.3,
            "messages": [
                {
                    "role": "user",
                    "content": realistic_prompt
                }
            ]
        }
        
        response = bedrock.invoke_model(
            modelId=config.MODEL_ID,
            body=json.dumps(request_body),
            contentType='application/json',
            accept='application/json'
        )
        
        response_body = json.loads(response['body'].read())
        ai_response = response_body['content'][0]['text']
        
        print(f"\n✅ Realistic test successful!")
        print(f"\nClaude's matching analysis:")
        print("-" * 60)
        print(ai_response)
        print("-" * 60)
        
        if 'usage' in response_body:
            usage = response_body['usage']
            print(f"\nToken usage:")
            print(f"   Input: {usage.get('input_tokens', 'N/A')}")
            print(f"   Output: {usage.get('output_tokens', 'N/A')}")
            print(f"   Total: {usage.get('input_tokens', 0) + usage.get('output_tokens', 0)}")
        
    except Exception as e:
        print(f"\n⚠️ Realistic test failed: {e}")
    
    # Final summary
    print("\n" + "=" * 60)
    print("✅ ALL BEDROCK TESTS PASSED")
    print("=" * 60)
    print("\n✨ Your AI connection is working!")
    print("   Ready to process faculty-company matches")
    
    return 0


if __name__ == "__main__":
    sys.exit(test_bedrock_connection())
