import speech_recognition as sr
import pyttsx3
import webbrowser
import datetime
import os
import wikipedia
import yt_dlp
from youtubesearchpython import VideosSearch
import torch
from diffusers import StableDiffusionPipeline
from deep_translator import GoogleTranslator
from time import strftime

engine = pyttsx3.init()
recognizer = sr.Recognizer()
wikipedia.set_lang("tr")
sd_pipe = None

def speak(text):
    print(f"Asistan: {text}")
    engine.say(text)
    engine.runAndWait()

def listen(timeout=7, phrase_limit=7):
    with sr.Microphone() as source:
        print("Dinliyorum...")
        recognizer.adjust_for_ambient_noise(source, duration=0.9)
        try:
            audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_limit)
        except sr.WaitTimeoutError:
            return ""
    try:
        query = recognizer.recognize_google(audio, language="tr-TR")
        print(f"Sen dedin ki: {query}")
        return query.lower()
    except:
        speak("Anlamadım...")
        return ""

def ensure_sd():
    global sd_pipe
    if sd_pipe is not None:
        return sd_pipe
    device = "cuda" if torch.cuda.is_available() else "cpu"
    dtype = torch.float16 if torch.cuda.is_available() else torch.float32
    sd_pipe = StableDiffusionPipeline.from_pretrained("CompVis/stable-diffusion-v1-4", torch_dtype=dtype)
    sd_pipe = sd_pipe.to(device)
    return sd_pipe

def generate_image_flow():
    speak("Nasıl bir görsel istiyorsun?")
    prompt_tr = listen(timeout=20, phrase_limit=20)
    if not prompt_tr:
        speak("Komutu alamadım.")
        return
    try:
        prompt_en = GoogleTranslator(source="tr", target="en").translate(prompt_tr)
    except:
        speak("Çeviri yapılamadı.")
        return
    speak("Görsel hazırlanıyor, biraz bekle.")
    pipe = ensure_sd()
    image = pipe(prompt_en).images[0]
    ts = strftime("%Y%m%d_%H%M%S")
    outpath = f"C:/Users/yigit/Downloads/sd_{ts}.png"
    image.save(outpath)
    speak("Görsel kaydedildi.")
    try:
        os.startfile(outpath)
    except:
        pass

def youtube_search_download():
    speak("Ne arayayım?")
    query = listen(timeout=10, phrase_limit=15)
    if not query:
        return
    videosSearch = VideosSearch(query, limit=5)
    results = videosSearch.result()["result"]
    for i, v in enumerate(results, 1):
        speak(f"{i}. {v['title']}")
    speak("Hangi numarayı indirmek istiyorsun?")
    num_words = {"bir":1,"iki":2,"üç":3,"dört":4,"beş":5,"1":1,"2":2,"3":3,"4":4,"5":5}
    choice = None
    while choice is None:
        ans = listen(timeout=6, phrase_limit=3)
        choice = num_words.get(ans, None)
        if choice is None:
            speak("Numarayı tekrar söyle.")
    link = results[choice-1]["link"]
    speak("MP3 mü video mu?")
    mode = listen(timeout=6, phrase_limit=3)
    if "mp3" in mode or "ses" in mode:
        ydl_opts = {
            "format": "bestaudio/best",
            "outtmpl": "C:/Users/yigit/Downloads/%(title)s.%(ext)s",
            "ffmpeg_location": r"C:\ffmpeg\bin",
            "postprocessors": [{"key":"FFmpegExtractAudio","preferredcodec":"mp3","preferredquality":"192"}],
        }
    else:
        ydl_opts = {"format":"best","outtmpl":"C:/Users/yigit/Downloads/%(title)s.%(ext)s"}
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([link])
    speak("İndirme tamam.")

def assistant():
    speak("Merhaba, test 1 2 3")
    speak("Hazırım, ne yapayım?")
    while True:
        q = listen()
        if not q:
            continue
        if "saat" in q:
            speak(datetime.datetime.now().strftime("Saat %H:%M"))
        elif "google" in q:
            speak("Ne arayayım?")
            term = listen(timeout=10, phrase_limit=15)
            if term:
                webbrowser.open(f"https://www.google.com/search?q={term}")
                speak(f"{term} için sonuçları açtım.")
        elif ("youtube" in q and "ara" in q) or ("youtube'da ara" in q):
            speak("YouTube'da ne arayayım?")
            term = listen(timeout=10, phrase_limit=15)
            if term:
                webbrowser.open(f"https://www.youtube.com/results?search_query={term.replace(' ','+')}")
                speak(f"YouTube'da {term} açılıyor.")
        elif "video indir" in q or "youtube indir" in q:
            youtube_search_download()
        elif "wikipedia" in q or "bilgi" in q:
            speak("Ne hakkında bilgi?")
            topic = listen(timeout=10, phrase_limit=15)
            if topic:
                try:
                    summary = wikipedia.summary(topic, sentences=2, auto_suggest=False)
                    speak(summary)
                except:
                    speak("Bilgi bulamadım.")
        elif "valorant" in q or "oyunu aç" in q:
            speak("Valorant açılıyor.")
            os.system(r'start "" "C:\Users\Public\Desktop\Riot Client.lnk"')
        elif "linkedin" in q:
            speak("Kimi arayayım LinkedIn'de?")
            person = listen(timeout=8, phrase_limit=10)
            if person:
                webbrowser.open(f"https://www.linkedin.com/search/results/people/?keywords={person.replace(' ','%20')}")
                speak(f"{person} için profilleri açtım.")
        elif "resim" in q or "görsel" in q or "çiz" in q or "foto" in q:
            generate_image_flow()
        elif "kapat" in q or "çık" in q:
            speak("Görüşürüz!")
            break
        else:
            speak("Bunu yapmayı henüz öğrenmedim.")

if __name__ == "__main__":
    assistant()
