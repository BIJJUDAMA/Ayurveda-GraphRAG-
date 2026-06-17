import os
import json
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

class SymptomProcessor:
    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            self.client = None
        else:
            self.client = genai.Client(api_key=api_key)

    def extract_symptoms(self, text: str):
        """
        Uses Gemini to extract a list of discrete symptoms from natural language.
        """
        if not self.client:
            print("Warning: Gemini API key missing. Using simple split.")
            return [s.strip() for s in text.split(",") if s.strip()]

        prompt = f"""
        You are a clinical intake assistant. 
        Extract a list of discrete medical symptoms from the following patient description.
        Return only a JSON array of strings.
        
        Patient: "{text}"
        """

        try:
            response = self.client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json"
                )
            )
            return json.loads(response.text)
        except Exception as e:
            print(f"Error extracting symptoms: {e}")
            return [s.strip() for s in text.split(",") if s.strip()]

if __name__ == "__main__":
    sp = SymptomProcessor()
    res = sp.extract_symptoms("I have a splitting headache, high fever since yesterday, and my whole body aches.")
    print(res)
