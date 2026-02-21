import asyncio
import aiohttp
from bs4 import BeautifulSoup

async def main():
    username = "G4bris"
    url = f"https://letterboxd.com/{username}/watchlist/"
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"}
    
    async with aiohttp.ClientSession() as session:
        async with session.get(url, headers=headers) as resp:
            html = await resp.text()
            soup = BeautifulSoup(html, "html.parser")
            posters = soup.find_all("div", class_="film-poster")
            for p in posters:
                img = p.find("img")
                if img and img.get("alt"):
                    print(img.get("alt"))

asyncio.run(main())
