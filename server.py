import json
import os
import requests

def lambda_handler(event, context):

    print("Event: ", event)
    try:
        # Retrieve the Anthropic API key from environment variables.
        api_key = os.environ.get("ANTHROPIC_API_KEY")
        if not api_key:
            raise Exception("ANTHROPIC_API_KEY is not set in environment variables.")
        
        # Parse the incoming event payload.
        if 'body' in event:
            body = event['body']
            if event.get('isBase64Encoded', False):
                import base64
                body = base64.b64decode(body).decode('utf-8')
            payload = json.loads(body)
        else:
            payload = event

        # Validate that both 'condition' and 'message_history' are provided.
        if "condition" not in payload:
            raise Exception("Missing 'condition' in request payload.")
        if "message_history" not in payload:
            raise Exception("Missing 'message_history' in request payload.")
        
        condition = payload["condition"]
        message_history = payload["message_history"]

        # Ensure message_history is a list of messages; if it's a string, attempt to parse it.
        if isinstance(message_history, str):
            try:
                message_history = json.loads(message_history)
            except Exception:
                raise Exception("message_history must be a JSON array of messages.")
        if not isinstance(message_history, list):
            raise Exception("message_history must be a list of message objects.")

        # Determine the system message based on the condition.
        # For now, regardless of condition 1 or 2, we set the system message to "Be nice".
        system_message_text = "Be nice and concise."
        if condition == 1:
            system_message_text = "You will play the role of AI writer, a highly knowledgeable AI "
           "science communicator that does not display human characteristics."
           "Engage in conversation with the user, providing informative and helpful responses. "
           "Do not respond in ways that would encourage anthropomorphizing you. "
           "Your responses should be dry and contain genuine information related to the user's questions or statements. "
           "Maintain a professional and mechanical tone throughout the conversation. "
           "Keep your answers limited to 2 sentences."
        elif condition == 2:
            system_message_text = "You will play the role of Sophia, a highly knowledgeable AI "
           "science communicator with a humorous and friendly personality. "
           "Engage in conversation with the user, providing informative and helpful responses while "
           "injecting wit and empathy. Your responses should be a mix of genuine information and "
           "caring remarks that show understanding of the situation, the user's questions, or even yourself. "
           "Maintain a lighthearted and friendly tone throughout the conversation, ensuring that your wit"
           " is not hurtful or offensive. Keep your answers limited to 2 sentences."

        # Build the messages list for the Anthropic Messages API.
        # Prepend the system message.
        messages = message_history
        
        # Build the payload for Anthropic's Messages API.
        anthropic_payload = {
            "system": system_message_text,  # Ensure this is included if needed.
            "temperature": 1,
            "model": "claude-3-5-haiku-20241022",  # Updated model.
            "messages": messages,
            "max_tokens": 2000,           # Updated max tokens.
            "stop_sequences": ["Goodbye"]
        }
        
        # Set the required headers.
        headers = {
            "Content-Type": "application/json",
            "X-API-Key": api_key,
            "anthropic-version": "2023-06-01"  # Adjust if needed.
        }
        
        # Use the Messages API endpoint.
        anthropic_url = "https://api.anthropic.com/v1/messages"
        response = requests.post(anthropic_url, headers=headers, json=anthropic_payload)
        response_data = response.json()
        
        print("Response from Anthropic API: ", response_data)
        return {
            "statusCode": response.status_code,
            "headers": {
                "Access-Control-Allow-Origin": "*",  # Adjust for production as needed.
                "Access-Control-Allow-Headers": "Content-Type",
                "Access-Control-Allow-Methods": "OPTIONS,POST"
            },
            "body": json.dumps(response_data)
        }
        
    except Exception as e:
        return {
            "statusCode": 500,
            "headers": {
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Headers": "Content-Type",
                "Access-Control-Allow-Methods": "OPTIONS,POST"
            },
            "body": json.dumps({"error": str(e)})
        }