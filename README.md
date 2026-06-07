This project was vibe-coded using Google Antigravity 2.0 — I'm exploring it as a new way to build projects faster with AI assistance. Still learning, still experimenting, building in public!

🟡 Work in progress — actively learning and iterating.
Feel free to open issues or drop feedback!

CineMatch is a sleek, AI-powered web app that helps you discover top-rated movies and TV shows you'll actually love — and tells you exactly where to stream them for free.

🚀 What It Does

Similar Movie Search — Type in movies you already love and CineMatch finds titles with matching themes, genres, and vibes
Genre Explorer — Browse across 12 genres (Action, Sci-Fi, Horror, Romance, and more) to surface critically acclaimed picks
Rating Filter — Slide to set a minimum IMDb-style rating so you only get the good stuff
Free Streaming Links — Each recommendation shows you where to watch it for free on Tubi, Pluto TV, YouTube, Plex, Roku Channel, and more
Dual Mode Engine — Works with a local movie database out of the box, or plug in your Gemini API key to unlock unlimited AI-driven recommendations

# Clone the repo
git clone https://github.com/Hemasree1738/Movie-recommendation-website.git
cd cinematch

# Install backend dependencies
pip install fastapi uvicorn

# Start the server
uvicorn main:app --reload
