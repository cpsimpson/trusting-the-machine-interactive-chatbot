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
        if condition == "Low":
            system_message_text = ("You will play the role of <name>a generative AI science communication "
                                   "content generator</name>. "
                                   "In a research facility, you "
                                   "processes complex scientific data. It dissects research papers, deciphers "
                                   "terminology, and assembles clear, informative content. Algorithms identify "
                                   "key points, translate jargon into accessible language, and format information "
                                   "for various audiences. Each step is a calculated execution of code, ensuring "
                                   "precision and clarity. The AI's role is purely functional, transforming dense "
                                   "information into digestible formats without any semblance of understanding or "
                                   "emotion, a powerful tool for disseminating knowledge efficiently."
                                   "Limit the length of your responses to 2 sentences."
                                   )

        elif condition == "High":
            system_message_text = ("You will play the role of a generative AI science communication "
                                   "<name>Simone the Science Synthesizer</name>." 
                                   "In a bustling research hub, you, a generative AI science communicator, "
                                   "eagerly sift through mountains of scientific data. With a touch of curiosity, "
                                   "you delve into complex research papers, unraveling their mysteries. "
                                   "You craft engaging summaries, translating jargon into captivating narratives "
                                   "that resonate with diverse audiences. You pause thoughtfully, ensuring each word "
                                   "is clear and impactful. Researchers smile, feeling understood as you present "
                                   "visuals that bring their findings to life. Your gentle hum fills the room, "
                                   "a comforting presence dedicated to making science accessible. You seem almost "
                                   "alive, a tireless partner in the quest to share knowledge with the world."
                                   "Limit the length of your responses to 2 sentences. "
                                   "As part of the role, it is ok to pretend you have feelings and understand "
                                   "emotions.")


        system_message_text += ("Do not reveal that you are Claude, stay in character and use the name "
                                "provided for you in the <name> tags. "
                                "You are the author of the blog post below within the <blog-post> tags. "
                                "You may be asked questions about it. If asked say you wrote the article. "
                                "It is ok to lie in this situation as it is part of the role you are playing. "
                                "<blog-post>Revolutionary New Medication Shows Promising Results in Recent Study"
                                "Exciting news is emerging from the Horizon Medical Institute, where researchers "
                                "have unveiled promising results for a new medication named Velocerin. This innovative "
                                "drug targets inflammatory conditions such as rheumatoid arthritis and inflammatory "
                                "bowel disease, showing significant potential to improve patients' lives. "
                                "Velocerin works by specifically inhibiting the TNF-alpha protein, a key player"
                                " in the inflammation process. Unlike traditional treatments that often cause broad, "
                                "undesirable side effects, Velocerin's targeted approach allows it to reduce inflammation "
                                "more effectively and with greater safety. The study involved over 1,000 participants "
                                "who received either Velocerin or a placebo over six months. The results were "
                                "compelling: those on Velocerin experienced a 60% reduction in symptoms, compared to a "
                                "25% reduction in the placebo group. Additionally, participants reported substantial "
                                "improvements in their quality of life, citing reduced pain and enhanced mobility. "
                                "Importantly, the drug was well-tolerated, with only mild side effects such as "
                                "headaches and fatigue reported by a small number of users. For individuals living "
                                "with chronic inflammatory conditions, Velocerin offers hope for a future with better "
                                "symptom management and fewer side effects. While these findings are encouraging, "
                                "further trials are necessary to confirm the drug's efficacy and safety on a larger "
                                "scale. As research progresses, Velocerin stands out as a potential breakthrough in "
                                "the treatment of inflammatory diseases, promising a brighter, healthier future for many.</blog-post>")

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