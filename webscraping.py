import requests
import datetime
import time
import gc

def scrape():
    print("scraping...")
    #Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36
    header = {'User-Agent': "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/136.0.0.0 Safari/537.36"}

    #Gets data from site
    gc.collect()
    r = requests.get("https://media-svt.stormgeo.com/vader/G%C3%B6teborg", headers=header)
    #r = requests.get("https://media-svt.stormgeo.com/vader/Uppsala", headers=header)
    data = r.text
    current_time = list(time.localtime(time.time()+2 * 3600))   #Annoying and probably ineff way to get the current time because of settime :)
    print(current_time)
    d = list(str(x) for x in current_time[0:3])
    for index, element in enumerate(d):
        if len(str(element)) < 2:
            d[index] = f"0{element}"
    d = "-".join(d)
    #wantedTime = f"{datetime.date.today()}T{hourInp}" # hourInp = 08:00:00 or 17:00:00
    total = []
    r.close()
    for index, hours in enumerate(["08:00:00", "12:00:00", "17:00:00"]):
    #for index, hours in enumerate(["22:00:00", "22:00:00", "22:00:00"]):
        total.append([])
        wantedTime = f"{d}T{hours}"
        find_temp = data.find(wantedTime)
        dataProc = data[find_temp:find_temp+250]
        find_symbol = data[find_temp:find_temp+300].find("symbol")+len("symbol")+4
        dataProc = dataProc[0:find_symbol]
        dataProc = dataProc.replace(" ","").replace("\r", "").replace(",","").replace('"',"").split("\n")
        
        #curDate = dataProc[0].replace("T", " ")
        #temp = dataProc[1].split(":")[1]
        #tempApp = dataProc[2].split(":")[1]
        #wind = dataProc[3].split(":")[1]
        #windDir = dataProc[4].split(":")[1]
        #percip = dataProc[5].split(":")[1]
        #symbol = dataProc[6].split(":")[1]
        try:
            total[index].extend([dataProc[0].replace("T", " "), dataProc[1].split(":")[1],dataProc[2].split(":")[1],dataProc[3].split(":")[1],dataProc[4].split(":")[1],dataProc[5].split(":")[1],dataProc[6].split(":")[1]])
        except: #dummy data, exception may occur if pico is started after 08:00:00
            total[index].extend([['9999-99-99 99:99:99', '9', '9', '9', '9', '9', '9']])
        print(total)
            
    del data, r
    gc.collect()
    return total
