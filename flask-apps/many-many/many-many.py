#!/usr/bin/python3

from flask import Flask, render_template, request, redirect, url_for
import mysql.connector, os, json

with open('secrets.json', 'r') as secretFile:
    creds = json.load(secretFile)['mysqlCredentials']

app = Flask(__name__)

@app.route('/')
def index():
    #return
    return render_template('base.html')


@app.route('/showAnimals', methods=['GET'])
def showAnimals():
    #show 'animals' table from KENSHI DATABASE
    connection = mysql.connector.connect(**creds)
    mycursor = connection.cursor()
    zoneID = request.args.get('zoneID')
    #if: show animals contained within a zone
    if zoneID is not None:
        mycursor.execute("""SELECT animals.animalID,name,organicORrobot,
                        baseMelee,baseDefense,factionID 
                        FROM animals 
                        JOIN spawn ON animals.animalID=spawn.spawnanimalID
                        JOIN zones ON zones.zoneID=spawn.spawnzoneID
                        WHERE zones.zoneID=%s""", 
                        (zoneID,)
                        )           
        myresult = mycursor.fetchall()
        #if: zone contains 1 or more animals
        if len(myresult) >= 1:
            animalName = myresult[0][1]
            mycursor.execute("""SELECT zoneName 
                            FROM zones 
                            WHERE zones.zoneID=%s""", 
                            (zoneID,)
                            )
            zoneName = mycursor.fetchone()
        #else: zone contains no animals
        else:
            mycursor.execute("""SELECT zoneName 
                            FROM zones 
                            WHERE zones.zoneID=%s""", 
                            (zoneID,)
                            )
            zoneName = mycursor.fetchone()
        pageTitle = f"Showing all Animals in Zone: {zoneID} -- {zoneName}"
    #else: show all animals and their stats
    else:
        mycursor.execute("""SELECT animals.animalID,name,organicORrobot, 
                        baseMelee,baseDefense,factionID 
                        FROM animals"""
                        )
        pageTitle = "Showing all Animals"
        myresult = mycursor.fetchall()
    #mycursor and connection .close() & return
    mycursor.close()
    connection.close()
    return render_template('animals.html',
                            animalList=myresult, 
                            pageTitle=pageTitle
                        )


@app.route('/showZones', methods=['GET'])
def showZones():
    #show 'zones' table for KENSHI DATBASE
    connection = mysql.connector.connect(**creds)
    mycursor = connection.cursor()
    animalID = request.args.get('animalID')
    #if: show all of the animals within a zone
    if animalID is not None:
        addAnimalZoneID = request.args.get('add_animal_spawn_id')
        #if: animal is being added to zone via 'spawn' bridge table
        if addAnimalZoneID is not None:
            mycursor.execute("""INSERT INTO spawn 
                            (spawnanimalID, spawnzoneID)
                            VALUES (%s, %s)""", 
                            (animalID, addAnimalZoneID)
                            )
            connection.commit()
        mycursor.execute("""SELECT zoneID,zoneName,environArid,
                        environGreen,environSwamp 
                        FROM zones 
                        JOIN spawn ON zones.zoneID=spawn.spawnzoneID
                        JOIN animals ON animals.animalID=spawn.spawnanimalID
                        WHERE animals.animalID=%s""", 
                        (animalID,)
                        )
        allZones = mycursor.fetchall()
        print(allZones)
        #if: selected Animal belongs to at least one zone
        if len(allZones) >= 1:
            mycursor.execute("""SELECT name 
                            FROM animals 
                            WHERE animalID=%s""",
                            (animalID,)
                            )
            animalName = mycursor.fetchone()
            mycursor.execute("""SELECT zones.zoneID,zoneName,
                            environArid,environGreen,environSwamp
                            FROM zones
                            WHERE zones.zoneID NOT IN (
                            SELECT spawnzoneID
                            FROM spawn
                            WHERE spawn.spawnanimalID=%s)
                            """, 
                            (animalID,)
                            )
            otherzones = mycursor.fetchall()
            print(otherzones)
        #else: selected Animal belongs to no zones
        else:
            mycursor.execute("""SELECT name 
                            FROM animals
                            WHERE animalID=%s""",
                            (animalID,)
                            )
            animalName = mycursor.fetchone()
            mycursor.execute("""SELECT zones.zoneID,zoneName,
                            environArid,environGreen,environSwamp
                            FROM zones
                            WHERE zones.zoneID NOT IN (
                            SELECT spawnzoneID
                            FROM spawn
                            WHERE spawn.spawnanimalID=%s)
                            """, 
                            (animalID,)
                            )
            otherzones = mycursor.fetchall()
            print(otherzones) 
        pageTitle = f"Showing all Zones containing the Animal: {animalName}"
    #else: show all zones and their stats
    else:
        mycursor.execute("""SELECT zones.zoneID,zoneName,environArid, 
                        environGreen,environSwamp 
                        FROM zones"""
                        )
        pageTitle = "Showing all Zones"
        allZones = mycursor.fetchall()
        otherzones = None
    #mycursor and connection .close() & return
    mycursor.close()
    connection.close()
    print(f"{animalID=}")
    return render_template('zones.html', 
                            zoneList=allZones, 
                            pageTitle=pageTitle,
                            otherzones=otherzones,  
                            animalID=animalID 
                            )


if __name__ == '__main__':
    app.run(port=5000, debug=True, host="0.0.0.0")