#!/usr/bin/env python3

import os
from rich.console import Console
from rich.table import Table
from flask import Flask, request, jsonify

LAST_ID = 0

class Bottle():
    def __init__(self, name, volume, content_type, vendor, proof):

        global LAST_ID 
        LAST_ID += 1 
        self._id = LAST_ID

        self._name = name[:10]
        self._volume = volume
        self._type = content_type[:8]
        self._vendor = vendor[:10]
        self._proof = proof

    def serialize(self):
        return {
            "id": self._id,
            "name": self._name,
            "volume": self._volume,
            "type": self._type,
            "vendor": self._vendor,
            "proof": self._proof
        }

    def to_string(self):
        return "| {:10} | {:6} | {:8} | {:10} | {:5} |".format(self._name,
                                                   self._volume,
                                                   self._type,
                                                   self._vendor,
                                                   self._proof
                                                  )

    def to_list(self):
        return [self._name,
                str(self._volume),
                self._type,
                self._vendor,
                str(self._proof)]                                                

class BottleShelf():
    def __init__(self):
        self._bottles = list()

    def add_bottle(self, bottle):
        self._bottles.append(bottle)

    def remove_bottle(self, bottle):
        self._bottles.remove(bottle)

    def find_bottle(self, name):
        for bottle in self._bottles:
            if bottle._name.lower() == name.lower():
                return bottle
        return None

    def to_string(self):
        out =  "|‾‾‾‾‾‾‾‾‾‾‾‾|‾‾‾‾‾‾‾‾|‾‾‾‾‾‾‾‾‾‾|‾‾‾‾‾‾‾‾‾‾‾‾|‾‾‾‾‾‾‾|\n"
        out += "|    NAME    | VOLUME |   TYPE   |   VENDOR   | PROOF |\n"
        out += "|____________|________|__________|____________|_______|\n"

        for bottle in self._bottles:
            out += bottle.to_string() + "\n"

        out += "|____________|________|__________|____________|_______|\n"
        return out

    def to_rich_table(self):
        table = Table()
        table.add_column("Name", justify="right", style="cyan", no_wrap=True)
        table.add_column("Volume", style="magenta")
        table.add_column("Type", justify="right", style="green")
        table.add_column("Vendor", justify="right", style="white")
        table.add_column("Proof", justify="right", style="red")

        for bottle in self._bottles:
            table.add_row(*(bottle.to_list()))
        
        return table
        

    def seed(self):
        self.add_bottle(Bottle("Jack Danie", 0.7, "whiskey", "Foreman", 42))
        self.add_bottle(Bottle("Jeager", 0.5, "liquor", "Wolfenbutt", 37))
        self.add_bottle(Bottle("Slivovica", 1, "spirit", "Dedko", 72))
        self.add_bottle(Bottle("Kofola", 1.5, "s. drink", "kofokofo", 72))

def welcome(console):
    console.rule("[bold red]Welcome to Bottle Shelf", align="center")
    print("")
    console.print(" [cyan bold]1. [white]List content")
    console.print(" [cyan bold]2. [white]Add bottle")
    console.print(" [cyan bold]3. [white]Remove bottle")
    console.print(" [cyan bold]4. [white]Find bottle")
    console.print(" [cyan bold]q. [white]Exit")
    console.print(" [bold red]Please make a choice: ")

def menu(shelf, console):
    while True:
        welcome(console)
        choice = input()

        if choice[0] == "1":
            # print(shelf.to_string())
            console.print(shelf.to_rich_table())
            
        elif choice[0] == "2":
            name = input("Enter bottle name: ")
            volume = input("Enter volume in litres: ")
            volume = float(volume)
            content_type = input("Enter type: ")
            vendor = input("Enter vendor: ")
            proof = input("Enter proof in %: ")
            proof = int(proof)
            shelf.add_bottle(Bottle(name, volume, content_type, vendor, proof))

        elif choice[0] == "3":
            name = input("Enter bottle name to find: ")
            bottle = shelf.find_bottle(name)
            if bottle != None:
                shelf.remove_bottle(bottle)
                print("Bottle has been removed.")
            else:
                print("Bottle not found!!! Nothing to remove.")

        elif choice[0] == "4":
            name = input("Enter bottle name to find: ")
            bottle = shelf.find_bottle(name)
            if bottle != None:
                print(bottle.to_string())
            else:
                print("Bottle not found!!!")

        elif choice[0] == "q":
            print("Exitting....")
            exit(0)

        else:
            print("Unknown choice. Try again.")

        input("Press any key to continue...")
        os.system("cls")

app = Flask(__name__)

@app.route("/api/v1")
def main_endpoint():
    return "Hello World from Flask API."

@app.route("/api/v1/bottles")
def bottles_endpoint():
    return [bottle.serialize() for bottle in shelf._bottles]
    
@app.route("/api/v1/bottles/<int:id>")
def bottle_endpoint(id):

    for bottle in shelf._bottles:
        if bottle._id == id:
            return bottle.serialize()
    
    return {"error": "Bottle not found"}, 404

@app.route("/api/v1/bottles/<int:id>", methods=["DELETE"])
def delete_bottle_endpoint(id):

    for bottle in shelf._bottles:
        if bottle._id == id:
            deleted_bottle = bottle.serialize()
            shelf.remove_bottle(bottle)
            return {"deleted_bottle": deleted_bottle}

    return {"error": "Bottle not found"}, 404

@app.route("/api/v1/bottles", methods=["POST"])
def add_bottle_endpoint():

    bottle_json = request.get_json()

    if bottle_json == None:
        return {"error": "No JSON data provided"}, 400

    if (
        bottle_json.get("name") == None or 
        bottle_json.get("volume") == None or 
        bottle_json.get("type") == None or 
        bottle_json.get("vendor") == None or 
        bottle_json.get("proof") == None
        ):
        return {"error": "Missing required fields"}, 400
    
    bottle = Bottle(
        bottle_json["name"],
        bottle_json["volume"],
        bottle_json["type"],
        bottle_json["vendor"],
        bottle_json["proof"]
    )

    shelf.add_bottle(bottle)

    return bottle.serialize(), 201
    
shelf = BottleShelf()
shelf.seed()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)