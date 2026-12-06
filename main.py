from PIL import Image, UnidentifiedImageError
import requests
import streamlit as st

# Prepare API key and API url
# refer https://api.nasa.gov/ for more API's
api_key = "hQT8T8cff8bHHtKrnJ8nJDjdDrJbwm8zwmT7gG9n"

url = f"https://science.nasa.gov/wp-json/wp/v2/apod-basic/?api_key={api_key}"

response1 = requests.get(url, timeout=15)
if response1.status_code == 200:
    data = response1.json()

    if isinstance(data, list):
        if not data:
            st.warning("No APOD entries returned.")
            st.stop()
        data = data[0]

    title = data.get("title", "No Title")
    media_type = data.get("media_type")
    # Prefer hdurl for the actual image file; fall back to url only if needed
    image_url = data.get("hdurl") or data.get("url")
    media_url = data.get("url")
    explanation = data.get("explanation", "")

    st.subheader(title)

    if media_type == "image" and image_url:
        image_filepath = "img.jpg"
        response2 = requests.get(image_url, timeout=30)
        response2.raise_for_status()

        with open(image_filepath, "wb") as file:
            file.write(response2.content)

        try:
            with Image.open(image_filepath) as img:
                img.verify()
            st.image(image_filepath, caption=title)
        except UnidentifiedImageError:
            st.error(
                f"Downloaded file from {image_url} is not a valid image "
                f"(Content-Type: {response2.headers.get('Content-Type')})."
            )
    elif media_type == "video" and media_url:
        st.video(media_url)

    # explanation contains HTML tags (<strong>, <a href=...>, <br>)
    st.markdown(explanation, unsafe_allow_html=True)
else:
    st.error(f"Failed to fetch data from NASA API: {response1.status_code}")