-- MySQL dump 10.13  Distrib 8.4.13, for Linux (x86_64)
--
-- Host: localhost    Database: KENSHI
-- ------------------------------------------------------
-- Server version	8.4.13-0ubuntu0.26.04.2

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `animals`
--

DROP TABLE IF EXISTS `animals`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `animals` (
  `animalID` int NOT NULL AUTO_INCREMENT,
  `name` text,
  `organicORrobot` text,
  `baseMelee` int DEFAULT NULL,
  `baseDefense` int DEFAULT NULL,
  `factionID` int DEFAULT NULL,
  PRIMARY KEY (`animalID`),
  KEY `fk_factionID` (`factionID`),
  CONSTRAINT `fk_factionID` FOREIGN KEY (`factionID`) REFERENCES `factions` (`factionID`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=19 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `animals`
--

LOCK TABLES `animals` WRITE;
/*!40000 ALTER TABLE `animals` DISABLE KEYS */;
INSERT INTO `animals` VALUES (1,'BeakThing','organic',35,35,3),(2,'Bonedog','organic',20,20,4),(3,'Gorillo','organic',60,60,6),(12,'test','organic',1,6,3);
/*!40000 ALTER TABLE `animals` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `factions`
--

DROP TABLE IF EXISTS `factions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `factions` (
  `factionID` int NOT NULL AUTO_INCREMENT,
  `factionName` text,
  `leaderName` text,
  `factionRace` text,
  `uniqueUnit` text,
  PRIMARY KEY (`factionID`)
) ENGINE=InnoDB AUTO_INCREMENT=13 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `factions`
--

LOCK TABLES `factions` WRITE;
/*!40000 ALTER TABLE `factions` DISABLE KEYS */;
INSERT INTO `factions` VALUES (1,'TheHolyNation','HolyLordPhoenix','Greenlander','Paladin'),(2,'UnitedCities','EmperorTengu','Diverse','Samurai'),(3,'Gutters',NULL,'Gutter','BeakThingAdult'),(4,'Wolves',NULL,'Wolf','BonedogAdult'),(5,'ShekKingdom','EsataTheStoneGolem','Shek','ShekWarrior'),(6,'Gorillos','GreatWhiteGorillo','WhiteGorillo','GorilloAdult'),(8,'test','test','test','test'),(10,'test3','test3','test35','test366'),(11,'test5','test5','test5','test5');
/*!40000 ALTER TABLE `factions` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `spawn`
--

DROP TABLE IF EXISTS `spawn`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `spawn` (
  `spawnzoneID` int NOT NULL,
  `spawnanimalID` int NOT NULL,
  PRIMARY KEY (`spawnzoneID`,`spawnanimalID`),
  KEY `spawn_ibfk_2` (`spawnanimalID`),
  CONSTRAINT `spawn_ibfk_1` FOREIGN KEY (`spawnzoneID`) REFERENCES `zones` (`zoneID`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `spawn_ibfk_2` FOREIGN KEY (`spawnanimalID`) REFERENCES `animals` (`animalID`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `spawn`
--

LOCK TABLES `spawn` WRITE;
/*!40000 ALTER TABLE `spawn` DISABLE KEYS */;
INSERT INTO `spawn` VALUES (11,1),(1,2),(3,2),(11,2),(11,3),(1,12),(2,12),(3,12);
/*!40000 ALTER TABLE `spawn` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `towns`
--

DROP TABLE IF EXISTS `towns`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `towns` (
  `townID` int NOT NULL AUTO_INCREMENT,
  `townname` text,
  `townZoneID` int NOT NULL,
  `isMajor` tinyint(1) DEFAULT NULL,
  `numBuilding` int DEFAULT NULL,
  `townFactionID` int DEFAULT NULL,
  `uniqueBuilding` text,
  PRIMARY KEY (`townID`,`townZoneID`),
  KEY `town_ibfk_1` (`townZoneID`),
  KEY `fk_townFactionID` (`townFactionID`),
  CONSTRAINT `fk_townFactionID` FOREIGN KEY (`townFactionID`) REFERENCES `factions` (`factionID`) ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT `town_ibfk_1` FOREIGN KEY (`townZoneID`) REFERENCES `zones` (`zoneID`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=15 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `towns`
--

LOCK TABLES `towns` WRITE;
/*!40000 ALTER TABLE `towns` DISABLE KEYS */;
INSERT INTO `towns` VALUES (1,'BadTeeth',1,1,30,1,NULL),(2,'Admag',3,1,18,5,NULL),(14,'testtown4',1,1,14,1,'testb2');
/*!40000 ALTER TABLE `towns` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `zones`
--

DROP TABLE IF EXISTS `zones`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `zones` (
  `zoneID` int NOT NULL AUTO_INCREMENT,
  `zoneName` text,
  `environArid` float DEFAULT NULL,
  `environGreen` float DEFAULT NULL,
  `environSwamp` float DEFAULT NULL,
  PRIMARY KEY (`zoneID`)
) ENGINE=InnoDB AUTO_INCREMENT=14 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `zones`
--

LOCK TABLES `zones` WRITE;
/*!40000 ALTER TABLE `zones` DISABLE KEYS */;
INSERT INTO `zones` VALUES (1,'OkransPride',0,100,0),(2,'TheSwamp',0,0,100),(3,'StennDesert',100,0,0),(11,'Vain',50,50,20),(12,'test5',14,13,15);
/*!40000 ALTER TABLE `zones` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-11-30  4:16:01
