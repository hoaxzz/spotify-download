import subprocess
import sys
from ytmusicapi import YTMusic

def install_package(package):
    subprocess.check_call([sys.executable, "-m", "pip", "install", package])

def download_songs():
    print("Initializing YouTube Music API...")
    yt = YTMusic()
    
    artist_name = "Visions of Atlantis"
    print(f"Searching for artist: {artist_name}")
    
    try:
        search_results = yt.search(artist_name, filter="artists")
        if not search_results:
            print(f"Artist '{artist_name}' not found on YouTube Music.")
            return

        artist_id = search_results[0]['browseId']
        print(f"Found Artist ID: {artist_id}")
        
        artist_details = yt.get_artist(artist_id)
        
        # Collect song URLs
        song_urls = []
        
        # Get Songs from "Songs" section (Top songs)
        if 'songs' in artist_details and 'results' in artist_details['songs']:
            print("Found 'Songs' section, gathering tracks...")
            for song in artist_details['songs']['results']:
                if 'videoId' in song:
                    song_urls.append(f"https://music.youtube.com/watch?v={song['videoId']}")
        
        # Get Albums (this is better for "all songs")
        # Note: getting *every* song from *every* album requires traversing albums.
        # For simplicity in this script, we'll try to get the main albums.
        if 'albums' in artist_details and 'results' in artist_details['albums']:
            print(f"Found {len(artist_details['albums']['results'])} albums. Processing...")
            for album in artist_details['albums']['results']:
                print(f"Fetching album: {album['title']}")
                try:
                    album_browse_id = album['browseId']
                    album_details = yt.get_album(album_browse_id)
                    for track in album_details['tracks']:
                        if 'videoId' in track:
                            song_urls.append(f"https://music.youtube.com/watch?v={track['videoId']}")
                except Exception as e:
                    print(f"Failed to fetch album {album['title']}: {e}")

        # Singles?
        if 'singles' in artist_details and 'results' in artist_details['singles']:
             print(f"Found {len(artist_details['singles']['results'])} singles/EPs. Processing...")
             for single in artist_details['singles']['results']:
                try:
                    if 'browseId' in single:
                        single_browse_id = single['browseId']
                        single_details = yt.get_album(single_browse_id) # Singles are structured like albums
                        for track in single_details['tracks']:
                            if 'videoId' in track:
                                song_urls.append(f"https://music.youtube.com/watch?v={track['videoId']}")
                except Exception as e:
                    print(f"Failed to fetch single {single['title']}: {e}")

        # Remove duplicates
        song_urls = list(set(song_urls))
        
        print(f"Found {len(song_urls)} unique songs.")
        
        if not song_urls:
            print("No songs found to download.")
            return

        # Write URLs to a file to pass to spotdl (cleaner than command line args for many files)
        with open("songs_to_download.txt", "w") as f:
            for url in song_urls:
                f.write(url + "\n")
        
        print("Starting download with spotdl...")
        # running spotdl on the list file
        # spotdl supports a file with urls? Check docs: usually just passing them as args works, 
        # or `spotdl < url_file.txt` (not in shell).
        # Let's pass them as arguments in batches to avoid command line length limits if necessary,
        # OR check if spotdl accepts a file input.
        # SpotDL CLI: `spotdl [urls]`. 
        # Checking spotdl help... `spotdl url1 url2 ...`
        # Safe bet: python subprocess calling spotdl for each or in batches.
        # BETTER: Use spotdl python library if possible, BUT we are avoiding API.
        # If we use `subprocess.run(["spotdl", url])`, it initiates a new process for each.
        # Faster: `spotdl url1 url2 ...`
        
        # Windows command line limit is 8191 characters.
        # We should batch them.
        
        batch_size = 20
        for i in range(0, len(song_urls), batch_size):
            batch = song_urls[i:i + batch_size]
            print(f"Downloading batch {i//batch_size + 1}/{len(song_urls)//batch_size + 1}...")
            subprocess.run(["spotdl"] + batch)

    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    download_songs()
