from google import genai
from google.genai import types

def main():
    client = genai.Client(api_key="")

    post_content = """
        Just spent the weekend testing three different pour-over coffee drippers—V60, 
        Kalita Wave, and Origami. The V60 gave the brightest acidity, while the Kalita 
        was much more forgiving with inconsistent grind sizes.
    """

    response = client.models.generate_content(
        model="gemini-3.8-flash",
        config=types.GenerateContentConfig(
            system_instruction=(
                "You categorize social media, journals posts into short, descriptive collection names. "
                "Rules:\n"
                "- Return ONLY the collection name (2 to 4 words).\n"
                "- Use Title Case.\n"
                "- Do not include quotes, punctuation, explanations, or extra text."
            ),
            temperature=0.3,
        ),
        contents=f"<post_content>\n{post_content}\n</post_content>",
    )

    print(response.text)

if __name__ == "__main__":
    main()
