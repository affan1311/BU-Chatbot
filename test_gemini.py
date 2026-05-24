import os
import asyncio
from dotenv import load_dotenv

load_dotenv()


def main_sync():
    key = os.getenv('GEMINI_API_KEY')
    if not key:
        print('GEMINI_API_KEY not set. Set it before running this script.')
        return
    try:
        import google.generativeai as genai
    except Exception as e:
        print('Failed to import google.generativeai:', e)
        return

    genai.configure(api_key=key)
    model = os.getenv('GEMINI_MODEL', 'gemini-1.0')
    print('Using model:', model)
    try:
        # Try chat completion
        if hasattr(genai, 'chat') and hasattr(genai.chat, 'create'):
            resp = genai.chat.create(model=model, messages=[
                {'author': 'system', 'content': 'You are a helpful assistant.'},
                {'author': 'user', 'content': 'Say hello in one short sentence.'}
            ])
            try:
                out = resp.output[0].content[0].text
            except Exception:
                try:
                    out = resp.candidates[0].content[0].text
                except Exception:
                    out = str(resp)
            print('Chat response:', out)
            return

        # Fallback to text.generate or generate
        if hasattr(genai, 'text') and hasattr(genai.text, 'generate'):
            out = genai.text.generate(model=model, input='Say hello in one short sentence.')
            try:
                print('Text response:', out.output[0].content[0].text)
            except Exception:
                print('Text response (raw):', out)
            return

        if hasattr(genai, 'generate'):
            out = genai.generate(model=model, prompt='Say hello in one short sentence.')
            print('Generate response:', out)
            return

        print('No supported API found on google.generativeai client')
    except Exception as e:
        print('Call failed:', e)


if __name__ == '__main__':
    main_sync()
