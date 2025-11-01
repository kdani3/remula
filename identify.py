import re
import utils

def get_curses_in_lyrics_by_line(lyrics):
    vrisidia_lines = []
    curses = get_curses_from_file()
    lyrics_lines = lyrics_translate_split(lyrics)

    for i, line in enumerate(lyrics_lines):
        words = [w.lower() for w in line.split()]
        for curse in curses:
            if curse in words:
                vrisidia_lines.append({lyrics_lines[i],lyrics_lines[i+1]})
    return vrisidia_lines 

def get_curses_from_file():

    with open('gr.txt', 'r') as f:
        meow = [c.strip().lower() for c in open('gr.txt').read().split('\n') if c.strip()]
    return meow



def get_timestamp(lyrics):
    timestamp_sets = []

    vrisidia_lines = get_curses_in_lyrics_by_line(lyrics)
    for vrisidia_pair in vrisidia_lines:
        section_timestamps = []

        for vrisidi in vrisidia_pair:
            matches = re.findall(r"\[(\d{1,2}:\d{2}(?::\d{2})?)", vrisidi)
            for timestamp in matches:
                timestamp = timestamp.split(".")[0].strip()
                timestamp_to_sec = utils.time_to_seconds(timestamp)
                section_timestamps.append(timestamp_to_sec)


        if len(section_timestamps) == 2:
            section_timestamps.sort()

        timestamp_sets.append(section_timestamps)

    print(timestamp_sets)
    return timestamp_sets



def lyrics_translate_split(lyrics):
    replacements = str.maketrans("ίήόάέώύ.,", "ιηοαεωυ  ")
    lyrics = lyrics.translate(replacements)

    print(lyrics)


    return  lyrics.split('\n')