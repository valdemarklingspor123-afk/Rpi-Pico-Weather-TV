# sh1107 driver demo code v319
# this code is intended for a 128*128 pixel display
# from machine import Pin, I2C
from machine import Pin, SPI
import sh1107
import gc
import sys
import time as time
import framebuf
import array
import math as mt

# full test code
#print('version ',sys.implementation)

#print('Initial free: {} allocated: {}'.format(gc.mem_free(), gc.mem_alloc()))
spi1 = SPI(1, baudrate=1_000_000, sck=Pin(14), mosi=Pin(15), miso=Pin(12))
#print('SPI created: {} allocated: {}'.format(gc.mem_free(), gc.mem_alloc()))
#print('display created: {} allocated: {}'.format(gc.mem_free(), gc.mem_alloc()))

width = 128
height = 64
display = sh1107.SH1107_SPI(width, height, spi1, Pin(21), Pin(20), Pin(13), rotate=0) #Skapar skärmvariabeln.
#print('display created: {} allocated: {}'.format(gc.mem_free(), gc.mem_alloc()))
display.contrast(0xff)
#---------------NOTES---------------
#Letters have 8 p width 8 p height
woffset = 8
hoffset = 8

display.flip()

def startUp(Seconds):
    x = 0
    y = 27
    y1 = 16
    txt = "Watt-Weather"
    tick = 0
    while tick <= Seconds:
        #Title
        display.text(txt, int((width-((len(txt))*woffset)))//2, 0)
        display.hline(0,10,128,1)
        
        #Clock
        #utc = time.time()
        curT = list(time.localtime(time.time() + 2 * 3600))
        t = curT
        for index, thing in enumerate(t):
            if len(str(thing)) < 2:
                t[index] = f"0{thing}"
        y, m, d, ho, mi, se = t[0], t[1], t[2], t[3], t[4], t[5]
    
        date = f"{y}-{m}-{d}"
        hour = f"{ho}:{mi}:{se}"
        
        display.text(date, int((width-((len(date))*woffset)))//2, y1)
        display.text(hour, int((width-((len(hour))*woffset)))//2, y1+10)
        
        ho = int(ho)
        if 6 <= ho and ho <= 18:
            sun((ho-6)*11-(ho-6)//3,y1+33)
        if 18 <= ho or ho <= 6:
            if 18 <= ho:
                moon((ho-18)*11-(ho-18)//3,y1+33)
            else:
                moon(64+ho*11-ho//3,y1+33)

        display.show()
        time.sleep(1)
        clearScreen()
        tick += 1

def secondPage(Seconds):
    weather_icons = {
    1: "sun",
    2: "partly",
    3: "partly",
    4: "cloud",
    5: "sun_rain",
    6: "sun_rain_thunder",
    7: "sun_snow_rain",
    8: "sun_snow",
    9: "rain",
    10: "rain",
    11: "rain_thunder",
    12: "snow_rain",
    13: "snow",
    15: "wind",
    16: "sunset",
    20: "moon",
    21: "moon_cloud",
    22: "moon_cloud",
    23: "moon_rain"
    }
    
    with open ("data.txt","r") as f:
        weather = []
        for line in f.readlines():
            line = line.strip("\n").strip("[").strip("]").replace("''","").replace(" ", "")
            weather.append([item.strip("'") for item in line.split(",")])
    
    for p in range (3):
        clearScreen()
        tick = 0
        symbol = int(weather[p][-1])
        funcs = weather_icons[symbol].split("_")
                            #x-7, y-7 if sun and ex cloud
        #Draw out weather icon
        for icon in funcs:
            if (icon == "sun" or icon == "moon") and len(funcs)>=2:
                coordinates = (57, 25)
            else:
                coordinates = (64,32)
            eval(f"{icon}{coordinates}")
        
        x0 = 8
        y0 = 7
        #Temperature
        display.large_text(f"{int(float(weather[p][1]))}", x0, y0, 1) #Actual temperature
        display.circle(x0+len(str(int(float(weather[p][1]))))*woffset+2, y0, 2, 1, False)
        display.large_text(f"~{int(float(weather[p][2]))}", x0, y0+hoffset+2, 1) #Apparent temperature
        display.circle(x0+len(str(f"~{int(float(weather[p][2]))}"))*woffset+2, y0+hoffset+2, 2, 1, False)
        
        x1 = 64
        y1 = 7
        #Time
        display.large_text(f"{weather[p][0][10:15]}", x1-len(str({weather[p][0][10:16]}))*woffset//4, y1, 1)
        
        #Winddir
        y2 = 54
        winddir = ""
        wind = int(weather[p][4]) #8 directions
        wind = wind//45
        if wind == 0 or wind == 8:
            winddir = "N"
        elif wind == 1:
            winddir = "NE"
        elif wind == 2:
            winddir = "E"
        elif wind == 3:
            winddir = "SE"
        elif wind == 4:
            winddir = "S"
        elif wind == 5:
            winddir = "SW"
        elif wind == 6:
            winddir = "W"
        else:
            winddir = "NW"
        display.large_text(f"{weather[p][3]}m/s {winddir}", x1-len(f"{weather[p][3]}m/s {winddir}")*woffset//2, y2, 1)
        
        #Percipitation
        x3 = 124
        y3 = 32-4
        rain = weather[p][5]
        
        display.large_text(f"{rain}mm", x3-len(f"{rain}mm")*woffset, y3, 1)
        #display.ellipse(x3-len(f"{rain}mm")*woffset//2,y3+hoffset+9,3,6,1)
        
        display.show()
        
        #Wait + loadingbar
        while tick < Seconds//3+1:
            display.hline(0,0,128*tick//(Seconds//3),1)
            display.show()
            time.sleep(1)
            tick += 1
            if tick > Seconds//3:
                for i in range(3):
                    display.scroll(-i,0)
                    display.show()
                for i in range(20):
                    display.scroll(i,0)
                    display.show()
    
def sun(x,y):
    radius = 5
    length = 3
    offset = 3
    display.circle(x,y,radius,1,True)
    display.line(x, y-radius-offset, x, y-radius-offset-length,1) #----n
    display.line(x+radius+offset-2, y-radius-offset+2, x+radius+offset+length-2, y-radius-offset-length+2,1) #ne
    display.line(x+radius+offset, y, x+radius+offset+length, y,1) #---e
    display.line(x+radius+offset-2, y+radius+offset-2, x+radius+offset+length-2, y+radius+offset+length-2,1) #se
    display.line(x, y+radius+offset, x, y+radius+offset+length,1) #---s
    display.line(x-radius-offset+2, y+radius+offset-2, x-radius-offset-length+2, y+radius+offset+length-2,1) #sw
    display.line(x-radius-offset, y, x-radius-offset-length, y,1) #---w
    display.line(x-radius-offset+2, y-radius-offset+2, x-radius-offset-length+2, y-radius-offset-length+2,1) #nw
    display.show()

def moon(x,y):
    radius = 10
    length = 4
    offset = 3
    display.ellipse(x,y,radius,radius,1)
    display.ellipse(x-radius//2-offset,y-2,radius//2 + 3,radius-3,1)
    display.fill_rect(x-radius//2-offset-length*2,y-10,radius//2 + 3,radius+7,0)
    display.fill_rect(x-radius//2-offset-length*2,y-10,radius//2 + 6,radius,0)
    display.show()

def partly(x,y):
    sun(x-7,y-7)
    cloud(x,y)
    display.show()
    
def cloud(x,y):
    radius = 7
    
    display.circle(x,y-2,radius,1,True)
    display.circle(x-7,y,radius-2,1,True)
    display.circle(x+7,y,radius-3,1,True)
    
    radius = radius-1
    display.circle(x,y-2,radius,0,True)
    display.circle(x-7,y,radius-2,0,True)
    display.circle(x+7,y,radius-3,0,True)
    display.show()

def rain(x,y):
    cloud(x,y)
    display.vline(x,y+7,4,1)
    display.vline(x-7,y+7,3,1)
    display.vline(x+6,y+7,6,1)
    display.show()

def thunder(x,y):
    offset = 2
    cloud(x,y)
    display.line(x-1,y+7, x + offset-1, y+9,1)
    display.line(x+1,y+7, x + offset+1, y+9,1)
    display.line(x + offset-1, y+9, x - offset-1, y+12,1)
    display.line(x + offset+1, y+9, x - offset+1, y+12,1)
    display.line(x - offset-1, y+12, x, y+14,1)
    display.line(x - offset+1, y+12, x, y+14,1)
    
    display.show()

def snow(x,y):
    cloud(x,y)
    display.rect(x-1,y+9,2,2,1)
    display.rect(x+8,y+9,2,2,1)
    display.rect(x+4,y+12,2,2,1)
    display.rect(x-4,y+12,2,2,1)
    display.rect(x-9,y+10,2,2,1)
    display.show()

def wind(x,y):
    display.hline(x-8,y-4,10,1)
    display.hline(x-4,y,10,1)
    display.hline(x-6,y+4,10,1)
    display.vline(x+1,y-5,1,1)
    display.vline(x+5,y-1,1,1)
    display.vline(x+3,y+3,1,1)
    display.show()

def clearScreen():
    display.fill(0)
    
def clearPart(y):
    display.fill_rect(0,y,128,64,0)
    display.show()

def showImg(index):
    with open ("imBin.txt", "r") as f:
        lines = f.readlines()
    
        picArray = []
        for line in lines:
            picArray.append(line.replace("\n","").replace("\r",""))
        f.close()

    start = 65*index
    end = 65
    picArray = picArray[start:start+end]
    
    for y in range(len(picArray)):
        for x in range(len(picArray[y])):
            display.pixel(x,y,not int(picArray[y][x]) > 0)
    picArray = []
    display.show()
