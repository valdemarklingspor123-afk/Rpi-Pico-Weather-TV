import sleepScr
import time
from webscraping import scrape
import screen as sc
import ntptime
from wifiConnect import Connect
import random
import gc
import machine

def writeToFile():
    gc.collect()
    with open("data.txt", "w", encoding="utf-8") as f:
        lines = scrape()
        for line in lines:
            f.write(str(line) + "\n")
            f.close()
    del lines

def connectInternet():
    print("Starting up the pico!")
    print("Connecting to wifi...")
    Connect("internet", "password")
    
        
def sync_time():
    try:
        ntptime.settime()
    except Exception as e:
        time.sleep(2)
        try:
            ntptime.settime()
        except:
            print("Kunde inte synka tid:", e)


def mainProgram():
    lastDay = time.localtime(time.time() + 2 * 3600)[2]

    while True:
        gc.collect()
        if 0 <= time.localtime(time.time() + 2 * 3600)[3] <= 6: #Nightmode
            sc.display.contrast(0)
        else:
            sc.display.contrast(0xff)
                
        sc.startUp(10)   #Display Screen
        try:
            sc.secondPage(20)
        except:
            pass
        
        if time.localtime(time.time() + 2 * 3600)[2] != lastDay: #Scrape cond
            machine.reset() #This is done to prevent memory issues, it seems my code creates a lot of fragmentation

if __name__ == "__main__":
    sc.showImg(0)
    connectInternet()
    sync_time()
    writeToFile()
    gc.collect()
    mainProgram()