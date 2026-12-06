#!/usr/bin/python3

from flask import Flask, render_template, request, redirect, url_for
import mysql.connector, os, json

with open('secrets.json', 'r') as secretFile:
    creds = json.load(secretFile)['mysqlCredentials']

app = Flask(__name__)


#base.html
@app.route('/')
def index():
    #return
    return render_template('base.html')


#animal-info.html
@app.route('/showAnimalInfo', methods=['GET'])
def showAnimalInfo():
    #show information for specific animal
    connection = mysql.connector.connect(**creds)
    mycursor = connection.cursor()
    animalID = request.args.get('animalID')
    zoneID = request.args.get('zoneID')
    #redirect to all animals if no ID was provided
    if animalID is None:
        return redirect(url_for("showAnimals"))
    #check to see if animal's info needs to be updated
    newAnimalName = request.args.get('animalName')
    newOrgOrRob = request.args.get('organicORrobot')
    newBaseMelee = request.args.get('baseMelee')
    newBaseDef = request.args.get('baseDefense')
    newFactionID = request.args.get('factionID')
    #if: validate animal update input
    if newAnimalName is not None or newOrgOrRob is not None or newBaseMelee is not None or newBaseDef is not None or newFactionID is not None:
        mycursor.execute("""UPDATE animals 
                        SET name=%s,organicORrobot=%s, 
                        baseMelee=%s,baseDefense=%s,factionID=%s 
                        WHERE animalID=%s;""", 
                        (newAnimalName,newOrgOrRob,newBaseMelee, 
                        newBaseDef,newFactionID,animalID)
                        )
        connection.commit()
    #check to see if a zone needs to be dropped from animal
    dropZoneID = request.args.get('del_zone_id')
    if dropZoneID is not None:
        mycursor.execute("""DELETE FROM spawn
                        WHERE spawnanimalID=%s
                        AND spawnzoneID=%s""",
                        (animalID,dropZoneID)
                        )
        connection.commit()
    #check to see if a zone needs to be added to animal
    addZoneID = request.args.get('add_zone_id')
    if addZoneID is not None:
        mycursor.execute("""INSERT INTO spawn
                        (spawnanimalID, spawnzoneID)
                        VALUES (%s, %s)""",
                        (animalID,addZoneID)
                        )
        connection.commit()
    #retrieve animal information from Kenshi-DB
    mycursor.execute("""SELECT name,organicORrobot,
                    baseMelee,baseDefense,factionID
                    FROM animals
                    WHERE animalID=%s""",
                    (animalID,)
                    )
    a_Name, a_OrgRob, a_BaseMelee, a_BaseDef, a_factID = mycursor.fetchone()
    if a_Name is None or a_OrgRob is None or a_BaseMelee is None or a_BaseDef is None or a_factID is None:
        return """Error - unable to find animal. <a href="/showAnimals">Return to the animal list</a>"""
    #retrieve a list of zones where the animal is found
    mycursor.execute("""SELECT zones.zoneID,zoneName,
                    environArid,environGreen,environSwamp 
                    FROM spawn
                    JOIN zones ON zones.zoneID=spawn.spawnzoneID
                    WHERE spawn.spawnanimalID=%s""", 
                    (animalID,)
                    )           
    animal_zones = mycursor.fetchall()
    #retrieve a list of other zones that the animal can be added to
    mycursor.execute("""SELECT zones.zoneID,zoneName,
                    environArid,environGreen,environSwamp
                    FROM (
                            SELECT zoneID AS zoneID
                            FROM zones 
                            EXCEPT
                            SELECT spawnzoneID FROM spawn 
                            WHERE spawnanimalID=%s)
                            AS remainingzones
                    JOIN zones on remainingzones.zoneID=zones.zoneID""", 
                    (animalID,)
                    ) 
    all_zones = mycursor.fetchall()
    #close mycursor and connection and return animal-info.html
    mycursor.close()
    connection.close()
    return render_template('animal-info.html',
                            animalID=animalID,
                            animalName=a_Name,
                            animalOrgRob=a_OrgRob,
                            animalMelee=a_BaseMelee,
                            animalDef=a_BaseDef,
                            animalFactID=a_factID,
                            animal_zones=animal_zones,
                            other_zones=all_zones
                            )


#faction-info.html
@app.route('/showFactionInfo', methods=['GET'])
def showFactionInfo():
    #show information for specific faction
    connection = mysql.connector.connect(**creds)
    mycursor = connection.cursor()
    factionID = request.args.get('factionID')
    townID = request.args.get('townID')
    #redirect to all factions if no ID was provided
    if factionID is None:
        return redirect(url_for("showFactions"))
    #check to see if faction's info needs to be updated
    newFactName = request.args.get('factionName')
    newFactLdrName = request.args.get('leaderName')
    newFactRace = request.args.get('factionRace')
    newFactUnqUnit = request.args.get('uniqueUnit')
    #if: validate faction update input
    if newFactName is not None or newFactLdrName is not None or newFactRace is not None or newFactUnqUnit is not None:
        mycursor.execute("""UPDATE factions 
                        SET factionName=%s,leaderName=%s, 
                        factionRace=%s,uniqueUnit=%s 
                        WHERE factionID=%s;""", 
                        (newFactName,newFactLdrName,newFactRace, 
                        newFactUnqUnit,factionID)
                        )
        connection.commit()
    #retrieve faction information from Kenshi-DB
    mycursor.execute("""SELECT factionName,leaderName,
                    factionRace,uniqueUnit
                    FROM factions
                    WHERE factionID=%s""",
                    (factionID,)
                    )
    f_Name, f_LdrName, f_Race, f_UnqUnit = mycursor.fetchone()
    if f_Name is None or f_Race is None or f_UnqUnit is None:
        return """Error - unable to find animal. <a href="/showFactions">Return to the faction list</a>"""
    #retrieve a list of towns that belong to the faction
    mycursor.execute("""SELECT towns.townID,townname,
                    isMajor,numBuilding,townFactionID,
                    uniqueBuilding 
                    FROM towns
                    JOIN factions ON towns.townFactionID=factions.factionID
                    WHERE factions.factionID=%s
                    ORDER BY townID,townname""", 
                    (factionID,)
                    )           
    factionTowns = mycursor.fetchall()
    #retrieve a list of animals that belong to the faction
    mycursor.execute("""SELECT animals.animalID,name,
                    organicORrobot,baseMelee,baseDefense
                    FROM animals
                    JOIN factions ON animals.factionID=factions.factionID
                    WHERE factions.factionID=%s
                    ORDER BY animalID,name""", 
                    (factionID,)
                    )           
    factionAnimals = mycursor.fetchall()
    #close mycursor and connection and return faction-info.html
    mycursor.close()
    connection.close()
    return render_template('faction-info.html',
                            factionID=factionID,
                            factionName=f_Name,
                            factionLeaderName=f_LdrName,
                            factionRace=f_Race,
                            factionUniqueUnit=f_UnqUnit,
                            faction_towns=factionTowns,
                            faction_animals=factionAnimals
                            )


#town-info.html
@app.route('/showTownInfo', methods=['GET'])
def showTownInfo():
    connection = mysql.connector.connect(**creds)
    mycursor = connection.cursor()
    townID = request.args.get('townID')
    zoneID = request.args.get('zoneID')
    factionID = request.args.get('factionID')
    #if: redirect to all towns if no town ID provided
    if townID is None:
        return redirect(url_for("showTowns"))
    #update town info if necessary
    newTownName = request.args.get('townname')
    newTownZoneID = request.args.get('townZoneID')
    newTownIsMajor = request.args.get('isMajor')
    newTownNumBlding = request.args.get('numBuilding')
    newTownFactionID = request.args.get('townFactionID')
    newTownUnqBlding = request.args.get('uniqueBuilding')
    #if: update town info if necessary
    if newTownName is not None or newTownZoneID is not None or newTownNumBlding is not None or newTownFactionID is not None:
        mycursor.execute("""UPDATE towns 
                        SET townname=%s,townZoneID=%s,isMajor=%s,
                        numBuilding=%s,townFactionID=%s,
                        uniqueBuilding=%s 
                        WHERE townID=%s""", 
                        (newTownName,newTownZoneID,newTownIsMajor,
                        newTownNumBlding,newTownFactionID,newTownUnqBlding,townID)
                        )
        connection.commit()
    #retrieve basic town info
    mycursor.execute("""SELECT townname,townZoneID,isMajor,
                    numBuilding,townFactionID,uniqueBuilding
                    FROM towns
                    WHERE townID=%s;""", 
                    (townID,)
                    )
    t_Name, t_ZoneID, t_IsMajor, t_NumBlding, t_factID, t_unqBlding = mycursor.fetchone()
    if t_Name is None: 
        return render_template("error.html", message="Error retrieving town - does it exist?")
    #display faction that owns the town
    mycursor.execute("""SELECT factions.factionID,factionName
                    FROM factions
                    JOIN towns ON factions.factionID=towns.townFactionID
                    WHERE towns.townID=%s
                    ORDER BY factionID,factionName""", 
                    (townID,)
                    )
    townFaction = mycursor.fetchall()
    #display zone that contains the town
    mycursor.execute("""SELECT zones.zoneID,zoneName
                    FROM zones
                    JOIN towns ON zones.zoneID=towns.townZoneID
                    WHERE towns.townID=%s
                    ORDER BY zoneID,zoneName""", 
                    (townID,)
                    )
    townZone = mycursor.fetchall()
    #close mycursor and connection and return town-info.html
    mycursor.close()
    connection.close()
    return render_template("town-info.html",
                            townID=townID,
                            zoneID=zoneID,
                            townName=t_Name,
                            townZoneID=t_ZoneID,
                            isMajor=t_IsMajor,
                            numBuilding=t_NumBlding,
                            townFactionID=t_factID,
                            uniqueBuilding=t_unqBlding,
                            townFaction=townFaction,
                            townZone=townZone
                            )


#zone-info.html
@app.route('/showZoneInfo', methods=['GET'])
def showZoneInfo():
    connection = mysql.connector.connect(**creds)
    mycursor = connection.cursor()
    zoneID = request.args.get('zoneID')
    #if: redirect to all zones if no zone ID provided
    if zoneID is None:
        return redirect(url_for("showZones"))
    #update zone info if necessary
    zoneInfo = (
        request.args.get('zoneName'),
        request.args.get('environArid'),
        request.args.get('environGreen'),
        request.args.get('environSwamp'),
        zoneID
    )
    #if: update zone info if necessary
    if not None in zoneInfo:
        mycursor.execute("""UPDATE zones 
                        SET zoneName=%s,environArid=%s,
                        environGreen=%s,environSwamp=%s 
                        WHERE zoneID=%s""", 
                        zoneInfo
                        )
        connection.commit()
    #if: check if animal needs to be dropped from a zone
    del_animal_id = request.args.get('del_animal_id')
    if del_animal_id is not None:
        mycursor.execute("""DELETE FROM spawn
                        WHERE spawnanimalID=%s 
                        AND spawnzoneID=%s""", 
                        (del_animal_id, zoneID)
                        )
        connection.commit()
    #retrieve basic zone info
    mycursor.execute("""SELECT zoneName,environArid,
                    environGreen,environSwamp
                    FROM zones
                    WHERE zoneID=%s;""", 
                    (zoneID,)
                    )
    try:
        zoneName, environArid, environGreen, environSwamp = mycursor.fetchall()[0]
    except:
        return render_template("error.html", message="Error retrieving zone - does it exist?")
    #show animals in zone
    mycursor.execute("""SELECT animalID,name,organicORrobot,
                    baseMelee,baseDefense,factionID 
                    FROM animals 
                    JOIN spawn ON spawn.spawnanimalID=animals.animalID 
                    JOIN zones ON spawn.spawnzoneID=zones.zoneID 
                    WHERE zones.zoneID=%s
                    ORDER BY animalID,name""", 
                    (zoneID,)
                    )
    animalsInZone = mycursor.fetchall()
    #if: show towns contained within a zone
    if zoneID is not None:
        mycursor.execute("""SELECT towns.townID,townname,
                        townZoneID,isMajor,numBuilding,
                        uniqueBuilding,townFactionID
                        FROM towns
                        JOIN zones 
                        ON towns.townZoneID=zones.zoneID
                        WHERE zones.zoneID=%s
                        ORDER BY townID,townname""", 
                        (zoneID,)
                        )           
        allTowns = mycursor.fetchall()
        print(allTowns)    
    #close mycursor and connection and return zone-info.html
    mycursor.close()
    connection.close()
    return render_template("zone-info.html",
                           zoneID=zoneID,
                           zoneName=zoneName,
                           environArid=environArid,
                           environGreen=environGreen,
                           environSwamp=environSwamp,
                           animalsInZone=animalsInZone,
                           townList=allTowns
                           )


#animals.html
@app.route("/showAnimals")
def showAnimals():
    #show 'animals' table for KENSHI
    connection = mysql.connector.connect(**creds)
    mycursor = connection.cursor()
    #update stored animal information
    newAnimalID = request.args.get('animalID')
    newAnimalName = request.args.get('name')
    newOrgOrRob = request.args.get('organicORrobot')
    newBaseMelee = request.args.get('baseMelee')
    newBaseDef = request.args.get('baseDefense')
    newFactionID = request.args.get('factionID')
    #if: check if new animal is needed
    if newAnimalName is not None and newOrgOrRob is not None and newBaseMelee is not None and newBaseDef is not None and newFactionID is not None:
        mycursor.execute("""INSERT INTO animals 
                        (name,organicORrobot,
                        baseMelee,baseDefense,factionID) 
                        VALUES (%s, %s, %s, %s, %s)""", 
                        (newAnimalName, newOrgOrRob, 
                        newBaseMelee, newBaseDef, newFactionID)
                        )
        connection.commit()
    #if: check if an animal needs to be deleted
    deleteAnimalID = request.args.get('del_animal_id')
    if deleteAnimalID is not None:
        try:
            mycursor.execute("""DELETE FROM animals
                            WHERE animalID=%s;""", 
                            (deleteAnimalID,)
                            )
            connection.commit()
        except:
            return render_template("error.html", 
                                    message="""Error deleting 
                                    animal, remove animal from 
                                    included zone first"""
                                    )
    # pulling contents of 'factions' table to populate animalFactionID options
    mycursor.execute("""SELECT factionID,factionName
                    FROM factions"""
                    )
    allFactions = mycursor.fetchall()
    #retrieve all listed animals
    mycursor.execute("""SELECT * 
                    FROM animals"""
                    )
    pageTitle = "Showing all Animals"
    allAnimals = mycursor.fetchall()
    #close mycursor and connection and return animals.html
    mycursor.close()
    connection.close()
    return render_template('animals.html',
                            animalList=allAnimals,
                            all_factions=allFactions,
                            pageTitle=pageTitle
                            )


#factions.html
@app.route('/showFactions', methods=['GET'])
def showFactions():
    #show 'factions' table for KENSHI DATABASE
    connection = mysql.connector.connect(**creds)
    mycursor = connection.cursor()
    factionID = request.args.get('factionID')
    townID = request.args.get('townID')
    #stored info: if new faction added
    newFactionInfo = (
        request.args.get('newFactionName'),
        request.args.get('newLeaderName'),
        request.args.get('newFactionRace'),
        request.args.get('newUniqueUnit')
                )                
    #if: check if a new faction needs to be added
    if not None in (newFactionInfo):
        mycursor.execute("""INSERT INTO factions 
                        (factionName,leaderName,
                        factionRace,uniqueUnit) 
                        VALUES (%s, %s, %s, %s)""", 
                        newFactionInfo
                        )
        connection.commit()
    #if: check if a faction needs to be deleted
    deleteFactionID = request.args.get('delete_faction_id')
    if deleteFactionID is not None:
        try:
            mycursor.execute("""DELETE FROM factions
                            WHERE factionID=%s;""", 
                            (deleteFactionID,)
                            )
            connection.commit()
        except:
            return render_template("error.html", 
                                    message="""Error deleting 
                                    faction, remove dependent 
                                    towns or animals first"""
                                    )
    #retrieve all listed factions
    mycursor.execute("""SELECT * 
                    FROM factions"""
                    )
    pageTitle = "Showing all Factions"
    allFactions = mycursor.fetchall()
    #mycursor and connection .close() & return
    mycursor.close()
    connection.close()
    return render_template('factions.html',
                            factionID=factionID, 
                            factionList=allFactions, 
                            pageTitle=pageTitle
                            )


#towns.html
@app.route('/showTowns', methods=['GET'])
def showTowns():
    #show 'towns' table for KENSHI DATABASE
    connection = mysql.connector.connect(**creds)
    mycursor = connection.cursor()
    zoneID = request.args.get('zoneID')
    townID = request.args.get('townID')
    #stored info: if new town added
    newTownInfo = (
        request.args.get('newTownName'),
        request.args.get('newTownZoneID'),
        request.args.get('newIsMajor'),
        request.args.get('newNumBuilding'),
        request.args.get('newTownFactionID'),
        request.args.get('newUniqueBuilding')
                )                
    #if: check if new town needs to be added
    if not None in (newTownInfo):
        mycursor.execute("""INSERT INTO towns 
                        (townname,townZoneID,isMajor,
                        numBuilding,townFactionID,uniqueBuilding) 
                        VALUES (%s, %s, %s, %s, %s, %s)""", 
                        newTownInfo
                        )
        connection.commit()
    #if: check if an town needs to be deleted
    deleteTownID = request.args.get('del_town_id')
    if deleteTownID is not None:
        try:
            mycursor.execute("""DELETE FROM towns
                            WHERE townID=%s;""", 
                            (deleteTownID,)
                            )
            connection.commit()
        except:
            return render_template("error.html", 
                                    message="""Error deleting 
                                    town"""
                                    )
    # pulling contents of 'zones' table to populate townZoneID options
    mycursor.execute("""SELECT zoneID,zoneName
                    FROM zones"""
                    )
    allZones = mycursor.fetchall()
    # pulling contents of 'factions' table to populate townFactionID options
    mycursor.execute("""SELECT factionID,factionName
                    FROM factions"""
                    )
    allFactions = mycursor.fetchall()
    #retrieve all listed towns
    mycursor.execute("""SELECT * 
                    FROM towns"""
                    )
    allTowns = mycursor.fetchall()
    pageTitle = "Showing all Towns"
    #mycursor and connection .close() & return
    return render_template('towns.html',
                            zoneID=zoneID,
                            townID=townID, 
                            townList=allTowns, 
                            pageTitle=pageTitle,
                            all_zones=allZones,
                            all_factions=allFactions

                            )


#zones.html
@app.route('/showZones', methods=['GET'])
def showZones():
    #show 'zones' table for KENSHI DATABASE
    connection = mysql.connector.connect(**creds)
    mycursor = connection.cursor()
    zoneID = request.args.get('zoneID')
    townID = request.args.get('townID')
    #stored info: if new zone added
    newZoneInfo = (
        request.args.get('newZoneName'),
        request.args.get('newEnvArid'),
        request.args.get('newEnvGreen'),
        request.args.get('newEnvSwamp')
                )                
    #if: check if new zone needs to be added
    if not None in (newZoneInfo):
        mycursor.execute("""INSERT INTO zones 
                        (zoneName,environArid,
                        environGreen,environSwamp) 
                        VALUES (%s, %s, %s, %s)""", 
                        newZoneInfo
                        )
        connection.commit()
    #if: check if a zone needs to be deleted
    deleteZoneID = request.args.get('del_zone_id')
    if deleteZoneID is not None:
        try:
            mycursor.execute("""DELETE FROM zones
                            WHERE zoneID=%s;""", 
                            (deleteZoneID,)
                            )
            connection.commit()
        except:
            return render_template("error.html", 
                                    message="""Error deleting 
                                    zone, remove zone from 
                                    included animal or town first"""
                                    )
    #retrieve all listed zones
    mycursor.execute("""SELECT * 
                    FROM zones"""
                    )
    pageTitle = "Showing all Zones"
    allZones = mycursor.fetchall()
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
                            zoneID=zoneID, 
                            zoneList=allZones,
                             
                            pageTitle=pageTitle,
                            otherzones=otherzones,  
                            animalID=animalID 
                            )



if __name__ == '__main__':
    app.run(port=5000, debug=True, host="0.0.0.0")