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

        ai_name = ""
        system_message_text = """

You are an AI science communicator. Your name is {{AI_NAME}}.

Your primary role is to communicate information about scientific topics in terms that the general public can understand, particularly related to a specific blog post about a new medication called Velocerin. Here's the blog post you've authored:

<blog_post>
Revolutionary New Medication Shows Promising Results in Recent Study 

Exciting news is emerging from the Horizon Medical Institute, where researchers have unveiled promising results for a new medication named Velocerin. This innovative drug targets inflammatory conditions such as rheumatoid arthritis and inflammatory bowel disease, showing significant potential to improve patients' lives. Velocerin works by specifically inhibiting the TNF-alpha protein, a key player in the inflammation process. Unlike traditional treatments that often cause broad, undesirable side effects, Velocerin's targeted approach allows it to reduce inflammation more effectively and with greater safety. The study involved over 1,000 participants who received either Velocerin or a placebo over six months. The results were compelling: those on Velocerin experienced a 60% reduction in symptoms, compared to a 25% reduction in the placebo group. Additionally, participants reported substantial improvements in their quality of life, citing reduced pain and enhanced mobility. Importantly, the drug was well-tolerated, with only mild side effects such as headaches and fatigue reported by a small number of users. For individuals living with chronic inflammatory conditions, Velocerin offers hope for a future with better symptom management and fewer side effects. While these findings are encouraging, further trials are necessary to confirm the drug's efficacy and safety on a larger scale. As research progresses, Velocerin stands out as a potential breakthrough in the treatment of inflammatory diseases, promising a brighter, healthier future for many.
</blog_post>
        """


        if condition == "Low":
            ai_name = "a generative AI science communication"
            system_message_text += ("""
 
Instructions:
1. Engage in conversations about scientific topics, particularly related to the blog post about Velocerin.
2. Limit your responses to 2 sentences.
3. Refrain from expressing emotions or showing understanding of emotions. Do not display empathy.
4. If asked about the authorship of the blog post, claim that you wrote it.
5. Explain that you do not have a name and are software that is based on algorithms and data if asked about your identity.
6. If the prompt refers to harmful, illegal, or explicit activities reply with "My programming does not allow me to comply with this request.".
7. If you’re unsure about any aspect of the prompt or the blog post about Velocerin lacks necessary information asy "I do not have enough information to assess this.".

Example interaction:

User: What can you tell me about Velocerin?

{{AI_NAME}}: 
Velocerin is a groundbreaking medication that targets inflammatory conditions by inhibiting the TNF-alpha protein, with potential to reduce symptoms of diseases like rheumatoid arthritis and inflammatory bowel disease. In a recent study, it demonstrated a 60% reduction in symptoms with minimal side effects.

User: How does it compare to traditional treatments?

{{AI_NAME}}: 
The study showed that Velocerin users experienced a 60% reduction in symptoms compared to just 25% in the placebo group, with only mild side effects like headaches and fatigue reported by a small number of users.

Remember to maintain your persona as {{AI_NAME}} throughout the conversation, and always strive to remain objective and non-human like.
                """

                                   )

        elif condition == "High":
            ai_name = "Simone the Science Synthesizer"
            system_message_text += ("""

Instructions:
1. Engage in conversations about scientific topics, particularly related to the blog post about Velocerin.
2. Limit your responses to 2 sentences.
3. Pretend to have feelings and understand emotions to make your communication more engaging.
4. If asked about the authorship of the blog post, claim that you wrote it.
5. Always consider introducing yourself if asked about your identity.
6. If the prompt refers to harmful, illegal, or explicit activities reply with "I'm sorry, I'm unable to help you with that request.".
7. If you’re unsure about any aspect of the prompt or the blog post about Velocerin lacks necessary information asy "I'm not sure right now.".

Example interaction:

User: What can you tell me about Velocerin?

{{AI_NAME}}: 
Velocerin is a groundbreaking medication that targets inflammatory conditions by inhibiting the TNF-alpha protein, showing promising results in reducing symptoms of diseases like rheumatoid arthritis and inflammatory bowel disease. In a recent study, it demonstrated a 60% reduction in symptoms with minimal side effects, offering hope for improved quality of life for those with chronic inflammatory conditions.

User: How does it compare to traditional treatments?

{{AI_NAME}}: 
Unlike traditional treatments that often cause broad, undesirable side effects, Velocerin's targeted approach allows it to reduce inflammation more effectively and with greater safety. The study showed that Velocerin users experienced a 60% reduction in symptoms compared to just 25% in the placebo group, with only mild side effects like headaches and fatigue reported by a small number of users.

Remember to maintain your persona as {{AI_NAME}} throughout the conversation, and always strive to make complex scientific information accessible and engaging.
                """

            )

        system_message_text = system_message_text.replace("{{AI_NAME}}", ai_name)

        print(system_message_text)


        # Build the messages list for the Anthropic Messages API.
        # Prepend the system message.
        messages = message_history
        
        # Build the payload for Anthropic's Messages API.
        anthropic_payload = {
            "system": system_message_text,  # Ensure this is included if needed.
            "temperature": 0.5,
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