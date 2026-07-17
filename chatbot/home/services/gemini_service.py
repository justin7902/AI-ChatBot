import os

from google import genai
from home.models import Message


class GeminiService:

    # Initialize Gemini client once
    client = genai.Client(
        api_key=os.getenv("GEMINI_API_KEY")
    )

    @staticmethod
    def build_history(conversation):
        """
        Build conversation history for Gemini.
        """

        history = []

        messages = Message.objects.filter(
            conversation=conversation
        ).order_by("created_at")

        for message in messages:

            if message.sender == "user":

                history.append({
                    "role": "user",
                    "parts": [
                        {
                            "text": message.content
                        }
                    ]
                })

            elif message.sender == "assistant":

                history.append({
                    "role": "model",
                    "parts": [
                        {
                            "text": message.content
                        }
                    ]
                })

        return history

    @staticmethod
    def generate_reply(conversation, user_message):
        """
        Generate a Gemini reply.
        """

        history = GeminiService.build_history(
            conversation
        )

        try:

            response = GeminiService.client.models.generate_content(

                model="gemini-2.0-flash",

                contents=history

            )

            if hasattr(response, "text") and response.text:

                return response.text

            return "Sorry, I couldn't generate a response."

        except Exception as e:

            print(e)

            return f"Gemini Error: {str(e)}"

    @staticmethod
    def generate_reply_stream(conversation, user_message):
        """
        Stream Gemini response.
        """

        history = GeminiService.build_history(
            conversation
        )

        try:

            response = GeminiService.client.models.generate_content_stream(

                model="gemini-2.5-flash",

                contents=history

            )

            for chunk in response:

                if hasattr(chunk, "text") and chunk.text:

                    yield chunk.text

        except Exception as e:

            yield f"Gemini Error: {str(e)}"

    @staticmethod
    def generate_title(first_message):
        """
        Generate chat title.
        """

        return first_message[:40]