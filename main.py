import os
import re
import json
from typing import Optional, List, Dict, Any
from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="CineMatch API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─────────────────────────────────────────
# Local Fallback Database (~60 top movies/shows)
# ─────────────────────────────────────────
LOCAL_MOVIES = [
    # Action
    {
        "title": "The Dark Knight",
        "year": "2008",
        "type": "Movie",
        "rating": 9.0,
        "genres": ["Action", "Crime", "Drama"],
        "synopsis": "When the menace known as the Joker wreaks havoc and chaos on the people of Gotham, Batman must accept one of the greatest psychological and physical tests of his ability to fight injustice.",
        "free_platforms": ["Pluto TV", "Tubi"],
        "watch_notes": "Streams free on Pluto TV and Tubi with ads."
    },
    {
        "title": "Mad Max: Fury Road",
        "year": "2015",
        "type": "Movie",
        "rating": 8.1,
        "genres": ["Action", "Sci-Fi", "Adventure"],
        "synopsis": "In a post-apocalyptic wasteland, a woman rebels against a tyrannical ruler in search for her homeland with the aid of a group of female prisoners, a psychotic worshiper, and a drifter named Max.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    {
        "title": "Gladiator",
        "year": "2000",
        "type": "Movie",
        "rating": 8.5,
        "genres": ["Action", "Drama", "Adventure"],
        "synopsis": "A former Roman General sets out to exact vengeance against the corrupt emperor who murdered his family and sent him into slavery.",
        "free_platforms": ["Pluto TV", "Plex"],
        "watch_notes": "Available to watch free on Pluto TV and Plex."
    },
    {
        "title": "John Wick",
        "year": "2014",
        "type": "Movie",
        "rating": 7.4,
        "genres": ["Action", "Thriller", "Crime"],
        "synopsis": "An ex-hit-man comes out of retirement to track down the gangsters that killed his dog and took everything from him.",
        "free_platforms": ["Tubi"],
        "watch_notes": "Frequently streams free on Tubi."
    },
    {
        "title": "Die Hard",
        "year": "1988",
        "type": "Movie",
        "rating": 8.2,
        "genres": ["Action", "Thriller"],
        "synopsis": "A New York City police officer tries to save his estranged wife and several others taken hostage by terrorists during a Christmas party at the Nakatomi Plaza in Los Angeles.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    # Sci-Fi
    {
        "title": "Inception",
        "year": "2010",
        "type": "Movie",
        "rating": 8.8,
        "genres": ["Sci-Fi", "Action", "Adventure"],
        "synopsis": "A thief who steals corporate secrets through the use of dream-sharing technology is given the inverse task of planting an idea into the mind of a C.E.O.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    {
        "title": "Interstellar",
        "year": "2014",
        "type": "Movie",
        "rating": 8.7,
        "genres": ["Sci-Fi", "Drama", "Adventure"],
        "synopsis": "When Earth becomes uninhabitable, a team of explorers travels through a wormhole in space in an attempt to ensure humanity's survival.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    {
        "title": "The Matrix",
        "year": "1999",
        "type": "Movie",
        "rating": 8.7,
        "genres": ["Sci-Fi", "Action"],
        "synopsis": "When a beautiful stranger leads computer hacker Neo to a forbidding underworld, he discovers the shocking truth--the life he knows is the elaborate deception of an evil cyber-intelligence.",
        "free_platforms": ["Tubi"],
        "watch_notes": "Available on Tubi (with ads)."
    },
    {
        "title": "Blade Runner 2049",
        "year": "2017",
        "type": "Movie",
        "rating": 8.0,
        "genres": ["Sci-Fi", "Mystery", "Drama"],
        "synopsis": "A new blade runner, LAPD Officer K, unearths a long-buried secret that has the potential to plunge what's left of society into chaos.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    {
        "title": "Dune",
        "year": "2021",
        "type": "Movie",
        "rating": 8.0,
        "genres": ["Sci-Fi", "Adventure", "Drama"],
        "synopsis": "A noble family becomes embroiled in a war for control over the galaxy's most valuable asset while its heir becomes plagued by visions of a dark future.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    # Comedy
    {
        "title": "Superbad",
        "year": "2007",
        "type": "Movie",
        "rating": 7.6,
        "genres": ["Comedy"],
        "synopsis": "Two co-dependent high school seniors are forced to deal with separation anxiety after their plan to stage a booze-soaked party goes awry.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    {
        "title": "The Grand Budapest Hotel",
        "year": "2014",
        "type": "Movie",
        "rating": 8.1,
        "genres": ["Comedy", "Drama"],
        "synopsis": "A writer relates his adventures at a renowned European resort hotel between the first and second World Wars with a concierge who is wrongly framed for murder.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    {
        "title": "The Hangover",
        "year": "2009",
        "type": "Movie",
        "rating": 7.7,
        "genres": ["Comedy"],
        "synopsis": "Three buddies wake up from a bachelor party in Las Vegas, with no memory of the previous night and the bachelor missing. They make their way around the city in order to find their friend.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    {
        "title": "Monty Python and the Holy Grail",
        "year": "1975",
        "type": "Movie",
        "rating": 8.2,
        "genres": ["Comedy", "Fantasy"],
        "synopsis": "King Arthur and his Knights of the Round Table embark on a surreal search for the Holy Grail, encountering many silly obstacles.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    # Drama
    {
        "title": "The Shawshank Redemption",
        "year": "1994",
        "type": "Movie",
        "rating": 9.3,
        "genres": ["Drama"],
        "synopsis": "Over the course of several years, two convicts form a friendship, seeking consolation and, eventually, redemption through basic compassion.",
        "free_platforms": ["Tubi", "Pluto TV"],
        "watch_notes": "Available to watch free on Tubi and Pluto TV."
    },
    {
        "title": "The Godfather",
        "year": "1972",
        "type": "Movie",
        "rating": 9.2,
        "genres": ["Drama", "Crime"],
        "synopsis": "The aging patriarch of an organized crime dynasty in postwar New York City transfers control of his clandestine empire to his reluctant youngest son.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    {
        "title": "Forrest Gump",
        "year": "1994",
        "type": "Movie",
        "rating": 8.8,
        "genres": ["Drama", "Romance"],
        "synopsis": "The history of the United States from the 1950s to the '70s unfolds from the perspective of an Alabama man with an IQ of 75, who yearns to be reunited with his childhood sweetheart.",
        "free_platforms": ["Pluto TV", "YouTube"],
        "watch_notes": "Streams free on Pluto TV and YouTube (Free with Ads)."
    },
    {
        "title": "Whiplash",
        "year": "2014",
        "type": "Movie",
        "rating": 8.5,
        "genres": ["Drama", "Music"],
        "synopsis": "A promising young drummer enrolls at a cut-throat music conservatory where his dreams of greatness are mentored by an instructor who will stop at nothing to realize a student's potential.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    # Horror
    {
        "title": "Get Out",
        "year": "2017",
        "type": "Movie",
        "rating": 7.8,
        "genres": ["Horror", "Mystery", "Thriller"],
        "synopsis": "A young African-American visits his white girlfriend's parents for the weekend, where his simmering uneasiness about their reception eventually reaches a boiling point.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    {
        "title": "The Shining",
        "year": "1980",
        "type": "Movie",
        "rating": 8.4,
        "genres": ["Horror", "Drama"],
        "synopsis": "A family heads to an isolated hotel for the winter where a sinister presence influences the father into violence, while his psychic son sees horrific forebodings from both past and future.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    {
        "title": "A Quiet Place",
        "year": "2018",
        "type": "Movie",
        "rating": 7.5,
        "genres": ["Horror", "Sci-Fi", "Thriller"],
        "synopsis": "A family struggles for survival in a world where most humans have been killed by blind but noise-sensitive monsters. They must communicate in sign language to keep from making noise.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    {
        "title": "Hereditary",
        "year": "2018",
        "type": "Movie",
        "rating": 7.3,
        "genres": ["Horror", "Drama", "Mystery"],
        "synopsis": "A grieving family is haunted by tragic and disturbing occurrences after the death of their secretive grandmother.",
        "free_platforms": ["Tubi", "Pluto TV"],
        "watch_notes": "Watch free on Tubi or Pluto TV."
    },
    # Romance
    {
        "title": "La La Land",
        "year": "2016",
        "type": "Movie",
        "rating": 8.0,
        "genres": ["Romance", "Drama", "Musical"],
        "synopsis": "While navigating their careers in Los Angeles, a pianist and an actress fall in love while attempting to reconcile their aspirations for the future.",
        "free_platforms": ["Tubi", "Pluto TV"],
        "watch_notes": "Streams free on Tubi and Pluto TV."
    },
    {
        "title": "About Time",
        "year": "2013",
        "type": "Movie",
        "rating": 7.8,
        "genres": ["Romance", "Drama", "Sci-Fi"],
        "synopsis": "At the age of 21, Tim discovers he can travel in time and change what happens and has happened in his own life. His decision to make his world a better place by getting a girlfriend turns out to have unexpected consequences.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    {
        "title": "Before Sunrise",
        "year": "1995",
        "type": "Movie",
        "rating": 8.1,
        "genres": ["Romance", "Drama"],
        "synopsis": "A young man and woman meet on a train in Europe, and wind up spending one evening together in Vienna. However, both know that this will probably be their only night together.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    {
        "title": "The Notebook",
        "year": "2004",
        "type": "Movie",
        "rating": 7.8,
        "genres": ["Romance", "Drama"],
        "synopsis": "An elderly man reads to a fellow nursing home resident the story of two young lovers whose romance was stalled by the onset of World War II and their different social classes.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    {
        "title": "Pride & Prejudice",
        "year": "2005",
        "type": "Movie",
        "rating": 7.8,
        "genres": ["Romance", "Drama"],
        "synopsis": "Sparks fly when spirited Elizabeth Bennet meets single, rich, and proud Mr. Darcy. But Mr. Darcy reluctantly finds himself falling in love with a woman beneath his class.",
        "free_platforms": ["Tubi", "Pluto TV"],
        "watch_notes": "Available to watch free on Tubi and Pluto TV."
    },
    # Thriller
    {
        "title": "Parasite",
        "year": "2019",
        "type": "Movie",
        "rating": 8.5,
        "genres": ["Thriller", "Drama", "Comedy"],
        "synopsis": "Greed and class discrimination threaten the newly formed symbiotic relationship between the wealthy Park family and the destitute Kim clan.",
        "free_platforms": ["Tubi", "Pluto TV"],
        "watch_notes": "Streams free on Tubi and Pluto TV."
    },
    {
        "title": "Se7en",
        "year": "1995",
        "type": "Movie",
        "rating": 8.6,
        "genres": ["Thriller", "Mystery", "Crime"],
        "synopsis": "Two detectives, a rookie and a veteran, hunt a serial killer who uses the seven deadly sins as his motives.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    {
        "title": "The Silence of the Lambs",
        "year": "1991",
        "type": "Movie",
        "rating": 8.6,
        "genres": ["Thriller", "Horror", "Crime"],
        "synopsis": "A young FBI cadet must receive the help of an incarcerated and manipulative cannibal killer to help catch another serial killer, a madman who skins his victims.",
        "free_platforms": ["Tubi", "Pluto TV"],
        "watch_notes": "Available free on Tubi and Pluto TV."
    },
    {
        "title": "Shutter Island",
        "year": "2010",
        "type": "Movie",
        "rating": 8.2,
        "genres": ["Thriller", "Mystery"],
        "synopsis": "In 1954, a U.S. Marshal investigates the disappearance of a murderer who escaped from a hospital for the criminally insane on Shutter Island.",
        "free_platforms": ["Pluto TV", "Tubi"],
        "watch_notes": "Streams free on Pluto TV and Tubi."
    },
    # Animation
    {
        "title": "Spirited Away",
        "year": "2001",
        "type": "Movie",
        "rating": 8.6,
        "genres": ["Animation", "Fantasy", "Adventure"],
        "synopsis": "During her family's move to the suburbs, a sullen 10-year-old girl wanders into a world ruled by gods, witches, and spirits, and where humans are changed into beasts.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    {
        "title": "Spider-Man: Into the Spider-Verse",
        "year": "2018",
        "type": "Movie",
        "rating": 8.4,
        "genres": ["Animation", "Action", "Sci-Fi"],
        "synopsis": "Teen Miles Morales becomes the Spider-Man of his universe and must join with five spider-powered individuals from other dimensions to stop a threat for all realities.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    {
        "title": "Coco",
        "year": "2017",
        "type": "Movie",
        "rating": 8.4,
        "genres": ["Animation", "Family", "Fantasy"],
        "synopsis": "Aspiring musician Miguel, confronted with his family's ancestral ban on music, enters the Land of the Dead to find his great-great-grandfather, a legendary singer.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    {
        "title": "Toy Story",
        "year": "1995",
        "type": "Movie",
        "rating": 8.3,
        "genres": ["Animation", "Adventure", "Comedy"],
        "synopsis": "A cowboy doll is profoundly threatened and jealous when a new spaceman action figure supplants him as top toy in a boy's bedroom.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    # Documentary
    {
        "title": "Free Solo",
        "year": "2018",
        "type": "Movie",
        "rating": 8.1,
        "genres": ["Documentary", "Adventure"],
        "synopsis": "Alex Honnold attempts to conquer the first free solo climb of the famed El Capitan's 3,000-foot vertical wall in Yosemite National Park.",
        "free_platforms": ["Tubi"],
        "watch_notes": "Available free on Tubi."
    },
    {
        "title": "The Social Dilemma",
        "year": "2020",
        "type": "Movie",
        "rating": 7.6,
        "genres": ["Documentary", "Drama"],
        "synopsis": "Explores the dangerous human impact of social networking, with tech experts sounding the alarm on their own creations.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    # TV Series / Shows
    {
        "title": "Breaking Bad",
        "year": "2008-2013",
        "type": "TV Series",
        "rating": 9.5,
        "genres": ["Drama", "Crime", "Thriller"],
        "synopsis": "A chemistry teacher diagnosed with inoperable lung cancer turns to manufacturing and selling methamphetamine with a former student in order to secure his family's future.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    {
        "title": "Stranger Things",
        "year": "2016-Present",
        "type": "TV Series",
        "rating": 8.7,
        "genres": ["Sci-Fi", "Horror", "Drama"],
        "synopsis": "When a young boy vanishes, a small town uncovers a mystery involving secret experiments, terrifying supernatural forces and one strange little girl.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    {
        "title": "Succession",
        "year": "2018-2023",
        "type": "TV Series",
        "rating": 8.9,
        "genres": ["Drama", "Comedy"],
        "synopsis": "The Roy family is known for controlling the biggest media and entertainment company in the world. However, their world changes when their father steps down.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    {
        "title": "Ted Lasso",
        "year": "2020-2023",
        "type": "TV Series",
        "rating": 8.8,
        "genres": ["Comedy", "Drama", "Sport"],
        "synopsis": "American college football coach Ted Lasso heads to London to manage AFC Richmond, a struggling English Premier League soccer team.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    {
        "title": "Sherlock",
        "year": "2010-2017",
        "type": "TV Series",
        "rating": 9.1,
        "genres": ["Mystery", "Crime", "Drama"],
        "synopsis": "A modern update finds the famous sleuth and his doctor partner solving crime in 21st century London.",
        "free_platforms": ["Tubi", "Pluto TV"],
        "watch_notes": "Streams free on Tubi and Pluto TV."
    },
    {
        "title": "Planet Earth II",
        "year": "2016",
        "type": "TV Series",
        "rating": 9.5,
        "genres": ["Documentary"],
        "synopsis": "David Attenborough returns with a new, high-definition immersive look at the natural wonders, habitats, and animals of Earth.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    {
        "title": "Arcane",
        "year": "2021-Present",
        "type": "TV Series",
        "rating": 9.0,
        "genres": ["Animation", "Action", "Sci-Fi"],
        "synopsis": "Set in the utopian region of Piltover and the oppressed underground of Zaun, the story follows the origins of two iconic League champions-and the power that will tear them apart.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    {
        "title": "Chernobyl",
        "year": "2019",
        "type": "TV Series",
        "rating": 9.4,
        "genres": ["Drama", "History"],
        "synopsis": "In April 1986, an explosion at the Chernobyl nuclear power plant in the Union of Soviet Socialist Republics becomes one of the world's worst man-made catastrophes.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    {
        "title": "The Last Dance",
        "year": "2020",
        "type": "TV Series",
        "rating": 9.1,
        "genres": ["Documentary", "Sport"],
        "synopsis": "Charting the rise of the 1990s Chicago Bulls, led by Michael Jordan, one of the most notable dynasties in sports history.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    {
        "title": "The Office",
        "year": "2005-2013",
        "type": "TV Series",
        "rating": 9.0,
        "genres": ["Comedy"],
        "synopsis": "A mockumentary on a group of typical office workers, where the workday consists of ego clashes, inappropriate behavior, and tedium.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    {
        "title": "Friends",
        "year": "1994-2004",
        "type": "TV Series",
        "rating": 8.9,
        "genres": ["Comedy", "Romance"],
        "synopsis": "Follows the personal and professional lives of six twenty to thirty-something-year-old friends living in the Manhattan borough of New York City.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    {
        "title": "Game of Thrones",
        "year": "2011-2019",
        "type": "TV Series",
        "rating": 9.2,
        "genres": ["Action", "Adventure", "Drama"],
        "synopsis": "Nine noble families fight for control over the lands of Westeros, while an ancient enemy returns after being dormant for millennia.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    {
        "title": "The Truman Show",
        "year": "1998",
        "type": "Movie",
        "rating": 8.2,
        "genres": ["Drama", "Comedy", "Sci-Fi"],
        "synopsis": "An insurance salesman discovers his whole life is actually a reality TV show broadcast around the clock to a global audience.",
        "free_platforms": ["Pluto TV", "Tubi"],
        "watch_notes": "Streams free on Pluto TV and Tubi."
    },
    {
        "title": "Eternal Sunshine of the Spotless Mind",
        "year": "2004",
        "type": "Movie",
        "rating": 8.3,
        "genres": ["Drama", "Romance", "Sci-Fi"],
        "synopsis": "When their relationship turns sour, a couple undergoes a medical procedure to have each other erased from their memories.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    {
        "title": "Fight Club",
        "year": "1999",
        "type": "Movie",
        "rating": 8.8,
        "genres": ["Drama", "Thriller"],
        "synopsis": "An insomniac office worker and a devil-may-care soap maker form an underground fight club that evolves into much more.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    # International & Indian Cinema
    {
        "title": "RRR (Telugu)",
        "year": "2022",
        "type": "Movie",
        "rating": 7.8,
        "genres": ["Action", "Adventure", "Drama"],
        "synopsis": "A tale of two legendary revolutionaries and their journey far away from home before they began fighting for their country in the 1920s.",
        "free_platforms": ["YouTube"],
        "watch_notes": "Available to watch free on YouTube or Netflix (Premium)."
    },
    {
        "title": "Baahubali: The Beginning (Telugu)",
        "year": "2015",
        "type": "Movie",
        "rating": 8.0,
        "genres": ["Action", "Drama", "Fantasy"],
        "synopsis": "In ancient India, an adventurous man becomes involved in a decadelong feud between two warring brothers for control over a legendary kingdom.",
        "free_platforms": ["YouTube", "Hotstar"],
        "watch_notes": "Streams free on Hotstar and YouTube."
    },
    {
        "title": "3 Idiots (Hindi)",
        "year": "2009",
        "type": "Movie",
        "rating": 8.4,
        "genres": ["Comedy", "Drama"],
        "synopsis": "Two friends search for their long-lost companion. They revisit their college days and recall the memories of their friend who inspired them to think differently.",
        "free_platforms": ["YouTube"],
        "watch_notes": "Available to watch free on YouTube."
    },
    {
        "title": "Dangal (Hindi)",
        "year": "2016",
        "type": "Movie",
        "rating": 8.3,
        "genres": ["Drama", "Biography", "Sport"],
        "synopsis": "Former wrestler Mahavir Singh Phogat and his two wrestler daughters struggle towards glory at the Commonwealth Games in the face of societal oppression.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    {
        "title": "Train to Busan (Korean)",
        "year": "2016",
        "type": "Movie",
        "rating": 7.6,
        "genres": ["Horror", "Action", "Thriller"],
        "synopsis": "While a zombie virus breaks out in South Korea, passengers struggle to survive on the train from Seoul to Busan.",
        "free_platforms": ["Tubi", "Pluto TV", "Plex"],
        "watch_notes": "Streams free on Tubi, Pluto TV, and Plex."
    },
    {
        "title": "Squid Game (Korean)",
        "year": "2021-Present",
        "type": "TV Series",
        "rating": 8.0,
        "genres": ["Action", "Thriller", "Drama"],
        "synopsis": "Hundreds of cash-strapped players accept a strange invitation to compete in children's games. Inside, a tempting prize awaits with deadly high stakes.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    {
        "title": "Crash Landing on You (Korean)",
        "year": "2019-2020",
        "type": "TV Series",
        "rating": 8.7,
        "genres": ["Romance", "Comedy", "Drama"],
        "synopsis": "A South Korean heiress accidentally paraglides into North Korea and is hidden by a military officer, leading to an unexpected romance.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    {
        "title": "Money Heist (La Casa de Papel) (Spanish)",
        "year": "2017-2021",
        "type": "TV Series",
        "rating": 8.2,
        "genres": ["Action", "Crime", "Mystery"],
        "synopsis": "An unusual group of robbers attempt to carry out the most perfect heist in Spanish history, stealing 2.4 billion euros from the Royal Mint of Spain.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    {
        "title": "Pan's Labyrinth (Spanish)",
        "year": "2006",
        "type": "Movie",
        "rating": 8.2,
        "genres": ["Fantasy", "Drama", "War"],
        "synopsis": "In the Falangist Spain of 1944, the young stepdaughter of a sadistic army officer escapes into an eerie but captivating fantasy world.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    {
        "title": "Demon Slayer: Mugen Train (Japanese)",
        "year": "2020",
        "type": "Movie",
        "rating": 8.2,
        "genres": ["Animation", "Action", "Fantasy"],
        "synopsis": "After a string of mysterious disappearances aboard a train, the Demon Slayer Corps sends its most formidable warriors to investigate.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    {
        "title": "Crouching Tiger, Hidden Dragon (Chinese)",
        "year": "2000",
        "type": "Movie",
        "rating": 7.9,
        "genres": ["Action", "Adventure", "Drama"],
        "synopsis": "A young Chinese warrior steals a sword from a famed swordsman and then escapes into a world of romantic adventure with a mysterious man in the frontier.",
        "free_platforms": ["Pluto TV", "Tubi"],
        "watch_notes": "Available to watch free on Pluto TV and Tubi."
    },
    {
        "title": "The Intouchables (French)",
        "year": "2011",
        "type": "Movie",
        "rating": 8.5,
        "genres": ["Comedy", "Drama"],
        "synopsis": "After he becomes a quadriplegic from a paragliding accident, an aristocrat hires a young man from the projects to be his caregiver.",
        "free_platforms": ["Tubi", "Pluto TV", "Plex"],
        "watch_notes": "Streams free on Tubi, Pluto TV, and Plex."
    },
    {
        "title": "Lagaan (Hindi)",
        "year": "2001",
        "type": "Movie",
        "rating": 8.1,
        "genres": ["Drama", "Sport"],
        "synopsis": "The people of a small village in Victorian India stake their future on a game of cricket against their ruthless British rulers.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    {
        "title": "Kantara (Kannada)",
        "year": "2022",
        "type": "Movie",
        "rating": 8.2,
        "genres": ["Action", "Thriller", "Fantasy"],
        "synopsis": "When greed paves the way for betrayal, scheming and rebellion, a young tribal protagonist reluctantly finds himself aligning with his forest-dwelling ancestors' legend.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    },
    {
        "title": "The Family Man (Hindi)",
        "year": "2019-Present",
        "type": "TV Series",
        "rating": 8.7,
        "genres": ["Action", "Comedy", "Drama"],
        "synopsis": "A middle-class man secretly works as an intelligence officer for the National Investigation Agency, juggling the pressure of family life and counter-terrorism.",
        "free_platforms": [],
        "watch_notes": "Not available for free (Subscription/Rent Only)."
    }
]

# ─────────────────────────────────────────
# Request Schemas
# ─────────────────────────────────────────
class MovieRecommendRequest(BaseModel):
    movies: List[str]
    type_filter: str = "All"      # "All", "Movie", "TV Series"
    min_rating: float = 0.0

class GenreRecommendRequest(BaseModel):
    genres: List[str]
    type_filter: str = "All"      # "All", "Movie", "TV Series"
    min_rating: float = 0.0

# ─────────────────────────────────────────
# Gemini Setup Helpers
# ─────────────────────────────────────────
def get_gemini_model(user_key: Optional[str] = None):
    try:
        import google.generativeai as genai
        key = user_key or os.environ.get("GEMINI_API_KEY", "")
        if not key:
            return None
        genai.configure(api_key=key)
        return genai.GenerativeModel("gemini-1.5-flash")
    except Exception:
        return None

# ─────────────────────────────────────────
# Local Fallback Algorithms
# ─────────────────────────────────────────
def local_recommend_similar(input_movies: List[str], type_filter: str, min_rating: float) -> List[Dict[str, Any]]:
    found_movies = []
    input_titles_lower = [m.strip().lower() for m in input_movies if m.strip()]
    
    for input_name in input_titles_lower:
        # Search for a match in local db
        for movie in LOCAL_MOVIES:
            if input_name in movie["title"].lower():
                found_movies.append(movie)
                break
                
    target_genres = set()
    target_titles = set()
    for m in found_movies:
        target_genres.update(m["genres"])
        target_titles.add(m["title"].lower())
        
    if not target_genres:
        # If no input movies matched local db, use default common genres based on keyword search
        target_genres = {"Action", "Sci-Fi", "Drama", "Thriller"}
        
    recommendations = []
    for m in LOCAL_MOVIES:
        # Exclude input movies
        if m["title"].lower() in target_titles or m["title"].lower() in input_titles_lower:
            continue
            
        # Filter by type
        if type_filter != "All" and m["type"] != type_filter:
            continue
            
        # Filter by min rating
        if m["rating"] < min_rating:
            continue
            
        # Calculate matching genres
        overlap = set(m["genres"]).intersection(target_genres)
        if not overlap and found_movies:
            continue
            
        score = len(overlap) * 3.0 + m["rating"]
        
        rec = m.copy()
        if found_movies:
            matched_str = ", ".join([f["title"] for f in found_movies])
            rec["similarity_reason"] = f"Shares genres ({', '.join(overlap)}) and thematic tones with {matched_str}."
        else:
            rec["similarity_reason"] = f"Top-rated title with elements matching your query."
            
        recommendations.append((score, rec))
        
    recommendations.sort(key=lambda x: x[0], reverse=True)
    return [r[1] for r in recommendations[:6]]

def local_recommend_by_genres(genres: List[str], type_filter: str, min_rating: float) -> List[Dict[str, Any]]:
    target_genres = [g.strip().lower() for g in genres if g.strip()]
    if not target_genres:
        return []
        
    recommendations = []
    for m in LOCAL_MOVIES:
        # Filter by type
        if type_filter != "All" and m["type"] != type_filter:
            continue
            
        # Filter by min rating
        if m["rating"] < min_rating:
            continue
            
        # Match overlapping genres
        movie_genres_lower = [mg.lower() for mg in m["genres"]]
        overlap = set(movie_genres_lower).intersection(target_genres)
        if not overlap:
            continue
            
        score = len(overlap) * 5.0 + m["rating"]
        
        rec = m.copy()
        recommendations.append((score, rec))
        
    recommendations.sort(key=lambda x: x[0], reverse=True)
    return [r[1] for r in recommendations[:8]]

# ─────────────────────────────────────────
# Routes
# ─────────────────────────────────────────
@app.get("/api/status")
async def status(x_gemini_api_key: Optional[str] = Header(None)):
    has_key = bool(x_gemini_api_key or os.environ.get("GEMINI_API_KEY", ""))
    return {
        "online": True,
        "has_key": has_key,
        "engine": "Gemini AI" if has_key else "Local Fallback Database"
    }

@app.post("/api/recommend/movies")
async def recommend_movies(
    req: MovieRecommendRequest,
    x_gemini_api_key: Optional[str] = Header(None)
):
    if not req.movies:
        raise HTTPException(400, "Please enter at least one movie name.")
        
    model = get_gemini_model(x_gemini_api_key)
    if not model:
        # Run local fallback
        recs = local_recommend_similar(req.movies, req.type_filter, req.min_rating)
        return {"recs": recs, "source": "local"}
        
    try:
        movies_str = ", ".join(req.movies)
        prompt = (
            f"You are CineMatch, an expert movie recommendation system. "
            f"The user wants recommendations for top-rated movies, series, or shows similar to: {movies_str}.\n"
            f"Filters to respect:\n"
            f"- Media Type: {req.type_filter} (If 'All', suggest both Movies and TV Series. If 'Movie', suggest only movies. If 'TV Series', suggest only television shows/series)\n"
            f"- Minimum Rating: {req.min_rating}/10 (Suggest items with a rating above this threshold)\n\n"
            f"Recommend exactly 6 distinct titles. "
            f"IMPORTANT: You are highly encouraged to suggest top-rated international and regional content spanning various languages (e.g. Indian languages like Hindi, Telugu, Tamil, Malayalam, Kannada; Korean; Spanish; Japanese; Chinese; French; German; etc.) in addition to English titles. "
            f"When recommending non-English content, provide the commonly known English/international title and append the language in parentheses, for example: 'RRR (Telugu)' or 'Parasite (Korean)' or 'Money Heist (Spanish)' or 'Train to Busan (Korean)' or 'The Intouchables (French)'.\n\n"
            f"For each recommendation, search your knowledge base and determine if it is currently available to watch for free on any legitimate, major free ad-supported streaming platforms in the US/global (like Tubi, Pluto TV, YouTube Free, Plex, Roku Channel, Freevee, Crackle, etc.).\n"
            f"If it is not available for free on any of these, state that it is not available for free.\n\n"
            f"Provide the results as a raw JSON array of objects. Do not include markdown code fences, '```json', or any other text before or after the JSON. "
            f"Each object in the array MUST have the following keys:\n"
            f"- \"title\": Title of the movie or show (with language in parentheses if non-English)\n"
            f"- \"year\": Release year (or span, e.g. \"2008-2013\")\n"
            f"- \"type\": Either \"Movie\" or \"TV Series\"\n"
            f"- \"rating\": Rating out of 10 (float)\n"
            f"- \"genres\": Array of strings representing genres\n"
            f"- \"synopsis\": Concise 2-sentence description of the story/plot\n"
            f"- \"similarity_reason\": A brief explanation of why this is recommended based on '{movies_str}'\n"
            f"- \"free_platforms\": Array of strings listing the free platforms (e.g. [\"Tubi\", \"Pluto TV\"]) where it can be watched legally for free. Empty array [] if not available for free.\n"
            f"- \"watch_notes\": A short description (e.g. \"Available on Tubi and Pluto TV for free with ads\" or \"Not available for free (Subscription/Rent Only)\")\n\n"
            f"JSON Output:"
        )
        
        resp = model.generate_content(prompt)
        raw_text = resp.text.strip()
        
        # Clean up any markdown json fences that Gemini might have returned
        if "```" in raw_text:
            match = re.search(r'```(?:json)?\s*([\s\S]*?)\s*```', raw_text)
            if match:
                raw_text = match.group(1).strip()
            else:
                raw_text = raw_text.replace("```json", "").replace("```", "").strip()
                
        recs = json.loads(raw_text)
        
        # Simple client validation and fallback check
        if not isinstance(recs, list):
            raise ValueError("Gemini did not return a list")
            
        return {"recs": recs, "source": "ai"}
        
    except Exception as e:
        # Fallback to local on any failure
        recs = local_recommend_similar(req.movies, req.type_filter, req.min_rating)
        return {"recs": recs, "source": "local", "error": f"AI error: {str(e)}"}

@app.post("/api/recommend/genres")
async def recommend_genres(
    req: GenreRecommendRequest,
    x_gemini_api_key: Optional[str] = Header(None)
):
    if not req.genres:
        raise HTTPException(400, "Please select at least one genre.")
        
    model = get_gemini_model(x_gemini_api_key)
    if not model:
        # Run local fallback
        recs = local_recommend_by_genres(req.genres, req.type_filter, req.min_rating)
        return {"recs": recs, "source": "local"}
        
    try:
        genres_str = ", ".join(req.genres)
        prompt = (
            f"You are CineMatch, an expert movie recommendation system. "
            f"The user wants recommendations for top-rated movies, series, or shows belonging to the genres: {genres_str}.\n"
            f"Filters to respect:\n"
            f"- Media Type: {req.type_filter} (If 'All', suggest both Movies and TV Series. If 'Movie', suggest only movies. If 'TV Series', suggest only television shows/series)\n"
            f"- Minimum Rating: {req.min_rating}/10 (Suggest items with a rating above this threshold)\n\n"
            f"Recommend exactly 8 distinct top-rated, highly popular titles. "
            f"IMPORTANT: You are highly encouraged to suggest top-rated international and regional content spanning various languages (e.g. Indian languages like Hindi, Telugu, Tamil, Malayalam, Kannada; Korean; Spanish; Japanese; Chinese; French; German; etc.) in addition to English titles. "
            f"When recommending non-English content, provide the commonly known English/international title and append the language in parentheses, for example: 'RRR (Telugu)' or 'Parasite (Korean)' or 'Money Heist (Spanish)' or 'Train to Busan (Korean)' or 'The Intouchables (French)'.\n\n"
            f"For each recommendation, search your knowledge base and determine if it is currently available to watch for free on any legitimate, major free ad-supported streaming platforms (like Tubi, Pluto TV, YouTube Free, Plex, Roku Channel, Freevee, Crackle, etc.).\n"
            f"If it is not available for free on any of these, state that it is not available for free.\n\n"
            f"Provide the results as a raw JSON array of objects. Do not include markdown code fences, '```json', or any other text before or after the JSON. "
            f"Each object in the array MUST have the following keys:\n"
            f"- \"title\": Title of the movie or show (with language in parentheses if non-English)\n"
            f"- \"year\": Release year (or span, e.g. \"2008-2013\")\n"
            f"- \"type\": Either \"Movie\" or \"TV Series\"\n"
            f"- \"rating\": Rating out of 10 (float)\n"
            f"- \"genres\": Array of strings representing genres\n"
            f"- \"synopsis\": Concise 2-sentence description of the story/plot\n"
            f"- \"free_platforms\": Array of strings listing the free platforms (e.g. [\"Tubi\", \"Pluto TV\"]) where it can be watched legally for free. Empty array [] if not available for free.\n"
            f"- \"watch_notes\": A short description (e.g. \"Available on Tubi and Pluto TV for free with ads\" or \"Not available for free (Subscription/Rent Only)\")\n\n"
            f"JSON Output:"
        )
        
        resp = model.generate_content(prompt)
        raw_text = resp.text.strip()
        
        # Clean up code fences
        if "```" in raw_text:
            match = re.search(r'```(?:json)?\s*([\s\S]*?)\s*```', raw_text)
            if match:
                raw_text = match.group(1).strip()
            else:
                raw_text = raw_text.replace("```json", "").replace("```", "").strip()
                
        recs = json.loads(raw_text)
        
        if not isinstance(recs, list):
            raise ValueError("Gemini did not return a list")
            
        return {"recs": recs, "source": "ai"}
        
    except Exception as e:
        # Fallback to local on any failure
        recs = local_recommend_by_genres(req.genres, req.type_filter, req.min_rating)
        return {"recs": recs, "source": "local", "error": f"AI error: {str(e)}"}

# Serve frontend static assets
os.makedirs("static", exist_ok=True)
app.mount("/", StaticFiles(directory="static", html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
