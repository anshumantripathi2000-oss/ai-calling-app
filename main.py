from flask import Flask, request, Response
import os
from twilio.twiml.voice_response import VoiceResponse
from openai import OpenAI

app = Flask(__name__)

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

@app.route("/", methods=["GET"])
def health():
    return "AI Calling App is running"

@app.route("/voice", methods=["POST"])
def voice():
    response = VoiceResponse()

    user_speech = request.form.get("SpeechResult", "")

    if not user_speech:
        gather = response.gather(
            input="speech",
            action="/voice",
            timeout=5
        )
        gather.say(
            "Hello, this is Trinket Bling calling. "
            "We are looking for jewellery distributors. "
            "Are you interested in partnering with us?"
        )
        return Response(str(response), mimetype="text/xml")

    ai_reply = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": "You are a professional sales caller for a premium jewellery brand."
            },
            {
                "role": "user",
                "content": user_speech
            }
        ]
    )

    response.say(ai_reply.choices[0].message.content)
    return Response(str(response), mimetype="text/xml")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 8080)))
