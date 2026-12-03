import network   # handles connecting to WiFi
import urequests # handles making and servicing network requests
import time

def Connect(ssidInp, passwordInp):
    sta_if = network.WLAN(network.WLAN.IF_STA)
    if not sta_if.isconnected():
        sta_if.active(True)
        sta_if.connect(ssidInp, passwordInp)
        tick = 0
        while not sta_if.isconnected():
            pass
        print("Connected to", ssidInp)
    else:
        print("Already connected!")