import machine
import network
import usocket as socket
import utime as time
import _thread
import json

# Define the IR emitter and Red LED (in this code Red LED is sometimes called as buzzer) pins
IR_emitter1 = machine.Pin(13, machine.Pin.OUT)
IR_emitter2 = machine.Pin(12, machine.Pin.OUT)
IR_emitter3 = machine.Pin(11, machine.Pin.OUT)
redLED_pin = machine.Pin(22, machine.Pin.OUT)
redLED_status = "Off"
colour1="green"
colour2="green"
colour3="green"

# Function to control the IR emitter
def control_ir_emitter(status):
    if status == "on":
        IR_emitter1.on()
        IR_emitter2.on()
        IR_emitter3.on()
    elif status == "off":
        IR_emitter1.off()
        IR_emitter2.off()
        IR_emitter3.off()

# Function to get the buzzer status
def get_redLED_status():
    return "On" if redLED_pin.value() == 1 else "Off"

# Experimentally found threshold value
Sensor_threshold = 60000

# Function to periodically check the ADC value and control the redLED
def check_adc_and_control_redLED():
    global redLED_status  # Declare redLED_status as global
    global colour1
    global colour2
    global colour3
    IRSensor1 = machine.ADC(26) # Configure GP26 as ADC pin.
    IRSensor2 = machine.ADC(27) # Configure GP27 as ADC pin.
    IRSensor3 = machine.ADC(28) # Configure GP28 as ADC pin.

    while True:
        colour1="green"
        colour2="green"
        colour3="green"
        IRSensor1_value = IRSensor1.read_u16() # read the value of the ADC pin and save it in a variable.
        IRSensor2_value = IRSensor2.read_u16() # read the value of the ADC pin and save it in a variable.
        IRSensor3_value = IRSensor3.read_u16() # read the value of the ADC pin and save it in a variable.
       
        #Printing out the values that the ADC pins are sensing not required for the actual code but there for testing purposes
        print("ADC Value1:", IRSensor1_value)
        print("ADC Value2:", IRSensor2_value)
        print("ADC Value:", IRSensor3_value)
       
        #The conditional statements that define when to turn on the LED and when to turn it off
        if IRSensor1_value > Sensor_threshold and IRSensor2_value < Sensor_threshold and IRSensor3_value < Sensor_threshold: # this is when the first sensor is blocked
            print("1st sensor blocked: 33% full; slow blinking LED")
            colour1="red"
            redLED_pin.toggle() # set the GP14 pin to toggle between 1 and 0.
            time.sleep(1.5)
       
        elif IRSensor1_value > Sensor_threshold and IRSensor2_value > Sensor_threshold and IRSensor3_value < Sensor_threshold: # this is when first and the second sensors are blocked
            print("2nd sensor blocked: 66% full; blinking LED")
            colour1="red"
            colour2="red"
            redLED_pin.toggle() # set the GP14 pin to toggle between 1 and 0.
            time.sleep(0.5)
       
        elif IRSensor1_value > Sensor_threshold and IRSensor2_value > Sensor_threshold and IRSensor3_value > Sensor_threshold:# this is when all sensors are blocked
            print("All three sensors blocked: Garbage can full; constant glowing LED")
            colour1="red"
            colour2="red"
            colour3="red"
            redLED_pin.on() # setting the GP14 pin to 1
           
        else:
            redLED_pin.off()
            time.sleep(1)
           
        redLED_status = get_redLED_status()  # Update redLED_status
        print("Red LED Status:", redLED_status)
        time.sleep(0.3)



# Creating a network connection
ssid = 'B06G01'       #Set access point name
password = '12345678'      #password
ap = network.WLAN(network.AP_IF)
ap.config(essid=ssid, password=password)
ap.active(True)            #activating

while ap.active() == False:
  pass
print('Connection is successful')
print(ap.ifconfig())

# Define HTTP response
def web_page():
    ir_emitter_status = get_ir_emitter_status()
    redLED_status = get_redLED_status()
    ir_emitter_color = "purple" if ir_emitter_status == "ON" else "black"
    buzzer_color = "red" if redLED_status == "On" else "gray"
   
    ir_emitter_colour1 = "red" if colour1 == "red" else "green"
    ir_emitter_colour2 = "red" if colour2 == "red" else "green"
    ir_emitter_colour3 = "red" if colour3 == "red" else "green"
   
    html = """<html>
<head>
<title>Garbage Status</title>
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<style>
html {
    background-color: #848a83f3;
}
.header {
position: relative;
display: flex;
align-items: center;
padding: 10px;
justify-content: space-between;
}
.header img {
width: 150px;
height: 70px;
margin-right: 10px;
}
.header h1 {
position: absolute;
left: 50%;
top: 50%;
transform: translate(-50%, -50%);
color: black;
font-family: Helvetica;
margin: 0;
padding: 0;
}
.button {
display: inline-block;
background-color: blue;
border: solid 0.1rem black;
border-radius: 0.2rem;
color: white;
padding: 0.35rem 0.85rem;
text-decoration: none;
font-size: 0.75rem;
margin: 0.35rem;
cursor: pointer;
}
.button1 {
background-color: green;
}
.button2 {
background-color: orange;
}
.container {
text-align: center;
margin-top: 20px;
}
table {
display: inline-block;
border-collapse: collapse;
border: solid black;
}
td, th {
border: 5px solid black;
padding: 5px;
}
tr:nth-child(1) {
background-color: #0b0b0b;
height: 2rem;
}
tr:nth-child(2),
tr:nth-child(3),
tr:nth-child(4) {
background-color: green;
height: 5rem;
}

.left-side {
flex: 1
margin-right: 50px
justify-content: space-between;
}

.right-side {
flex: 2
display: flex
flex-direction: column
align-items: flex-start
position: relative;
margin-right: 500px;
margin-top:30px;
justify-content: space-between;
}

.container {
    display: flex;
    justify-content: space-between;
}

.circle {
width: 20px;
height: 20px;
border-radius: 50%;
display: inline-block;
margin-left: 10px;
}
.centered {
text-align: center;
}
</style>
    <script>
        function updateStatus() {
            var xhr = new XMLHttpRequest();
            xhr.onreadystatechange = function() {
                if (xhr.readyState == 4 && xhr.status == 200) {
                    var data = JSON.parse(xhr.responseText);
                    document.getElementById("irEmitterStatus").innerHTML = data.irEmitterStatus;
                    var irEmitterColor = data.irEmitterStatus === "ON" ? "purple" : "black";
                    document.getElementById("irEmitterIndicator").style.backgroundColor = irEmitterColor;
                    document.getElementById("RedLEDStatus").innerHTML = data.RedLEDStatus;
                    var buzzerColor = data.RedLEDStatus === "On" ? "red" : "gray";
                    document.getElementById("buzzerIndicator").style.backgroundColor = buzzerColor;
                    ir_emitter_colour1 = data.ir_emitter_colour1;
                    ir_emitter_colour2 = data.ir_emitter_colour2;
                    ir_emitter_colour3 = data.ir_emitter_colour3;
                    document.getElementById("33%full").style.backgroundColor = "" + ir_emitter_colour1 + "";
                    document.getElementById("66%full").style.backgroundColor = "" + ir_emitter_colour2 + "";
                    document.getElementById("99%full").style.backgroundColor = "" + ir_emitter_colour3 + "";
                }
            };
            xhr.open("GET", "/status", true);
            xhr.send();
            }
        setInterval(updateStatus, 1000); // Refresh every 1 second
    </script>
    </head>
    <body>
   
<div class="container">
    <div class="left-side">
        <p>IR Emitter: <strong id="irEmitterStatus">""" + ir_emitter_status + """</strong><div class="circle" id="irEmitterIndicator" style="background-color: """ + ir_emitter_color + """;"></div></p>
        <p>RedLED Status: <strong id="RedLEDStatus">""" + redLED_status + """</strong><div class="circle" id="buzzerIndicator" style="background-color: """ + buzzer_color + """;"></div></p>
        <p><a href="/?ir_emitter_pin=on"><button class="button">IR Emitter ON</button></a></p>
        <p><a href="/?ir_emitter_pin=off"><button class="button button2">IR Emitter OFF</button></a></p>
    </div>
    <div class="right-side">
        <div class="header">
            <h1>Garbage Status</h1>
        </div>
<div class="header">
            <h1>             </h1>
        </div>
        <p style="text-align: center; color: black; font-family: Helvetica; margin-bottom: 20px;">University of Victoria 3800 Finnerty Rd</p>
            <table>
            <tr style="color: white" id="table1">
            <th>Garbage Bin 1</th>
            </tr>
            <tr id="99%full" style="background-color:""" + ir_emitter_colour3 + """">
            <th></th>
            </tr>
            <tr id="66%full"style="background-color:""" + ir_emitter_colour2 + """">
            <th></th>
            </tr>
            <tr id="33%full" style="background-color:""" + ir_emitter_colour1 + """">
            <th></th>
            </tr>
            </table>  
        </div>
    </body>
    </html>"""
    return html

#_thread.start_new_thread(web_page, (colour1, colour2, colour3))
# Function to get the IR emitter status
def get_ir_emitter_status():
    if IR_emitter1.value() == 1 and IR_emitter2.value() == 1 and IR_emitter3.value() == 1:
        return "ON"
    else:
        return "OFF"

def get_status():
    status = {
        "irEmitterStatus": get_ir_emitter_status(),
        "RedLEDStatus": redLED_status,
        "ir_emitter_colour1": colour1,
        "ir_emitter_colour2": colour2,
        "ir_emitter_colour3": colour3,
    }
    return json.dumps(status)

# Start the ADC monitoring function in a separate thread
_thread.start_new_thread(check_adc_and_control_redLED, ())


# Create a socket server
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.bind(('', 80))
s.listen(5)

while True:
    conn, addr = s.accept()
    print('Got a connection from %s' % str(addr))
    request = conn.recv(1024)
    if request:
        request = str(request)
        print('Content = %s' % request)
        buzzer_on = request.find('/?redLED_pin=on') #buzzer is the red LED
        buzzer_off = request.find('/?redLED_pin=off')
        ir_emitter_on = request.find('/?ir_emitter_pin=on')
        ir_emitter_off = request.find('/?ir_emitter_pin=off')

    if buzzer_on == 6:
        print('BUZZER ON')
        redLED_pin.value(1)
    elif buzzer_off == 6:
        print('BUZZER OFF')
        redLED_pin.value(0)

    if ir_emitter_on == 6:
        print('IR EMITTER ON')
        control_ir_emitter("on")
    elif ir_emitter_off == 6:
        print('IR EMITTER OFF')
        control_ir_emitter("off")

    if request.find("/status") == 6:
        response = get_status()
        conn.send("HTTP/1.1 200 OK\n")
        conn.send("Content-Type: application/json\n")
        conn.send("Connection: close\n\n")
        conn.sendall(response)
    else:
        response = web_page()
        conn.send("HTTP/1.1 200 OK\n")
        conn.send("Content-Type: text/html\n")
        conn.send("Connection: close\n\n")
        conn.sendall(response)
    conn.close()

#


#             function garbagefillstatus(ir_emitter_colour1, ir_emitter_colour2, ir_emitter_colour3) {
#             if(ir_emitter_colour1 == "red" && ir_emitter_colour2 == "green" && ir_emitter_colour3 == "green"){
#                 return 33%;
#             }
#             else if(ir_emitter_colour1 == "red" && ir_emitter_colour2 == "red" && ir_emitter_colour3 == "green"){
#                 return "66%";
#             }
#             else if(ir_emitter_colour1 == "red" && ir_emitter_colour2 == "red" && ir_emitter_colour3 == "red"){
#                 return "99%";
#             }   
#             else{
#             return "0%";
#             }

#  document.getElementById("PL").innerHTML = `Garbage Fill Status: ${garbagefillstatus(ir_emitter_colour1, ir_emitter_colour2, ir_emitter_colour3)}; 
