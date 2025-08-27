-- MySQL dump 10.13  Distrib 5.7.41, for Win64 (x86_64)
--
-- Host: localhost    Database: blood_bank
-- ------------------------------------------------------
-- Server version	5.7.41-log

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `blood_availability`
--

DROP TABLE IF EXISTS `blood_availability`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `blood_availability` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `blood_group_reference` int(11) NOT NULL,
  `hospital_reference` int(11) NOT NULL,
  `unit_stock` varchar(45) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `hospital_reference_idx` (`hospital_reference`),
  KEY `blood_group_reference_idx` (`blood_group_reference`),
  CONSTRAINT `blood_group_reference` FOREIGN KEY (`blood_group_reference`) REFERENCES `blood_groups` (`id`),
  CONSTRAINT `hospital_reference` FOREIGN KEY (`hospital_reference`) REFERENCES `hospital_registration` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `blood_availability`
--

LOCK TABLES `blood_availability` WRITE;
/*!40000 ALTER TABLE `blood_availability` DISABLE KEYS */;
INSERT INTO `blood_availability` VALUES (1,1,1,'7'),(2,2,1,'1');
/*!40000 ALTER TABLE `blood_availability` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `blood_groups`
--

DROP TABLE IF EXISTS `blood_groups`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `blood_groups` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `blood_group` varchar(45) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=3 DEFAULT CHARSET=utf8mb4;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `blood_groups`
--

LOCK TABLES `blood_groups` WRITE;
/*!40000 ALTER TABLE `blood_groups` DISABLE KEYS */;
INSERT INTO `blood_groups` VALUES (1,'A+'),(2,'B+');
/*!40000 ALTER TABLE `blood_groups` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `camp`
--

DROP TABLE IF EXISTS `camp`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `camp` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `camp_name` varchar(45) DEFAULT NULL,
  `camp_date` date DEFAULT NULL,
  `camp_contact_person_name` varchar(45) DEFAULT NULL,
  `camp_contact_person_contact` varchar(45) DEFAULT NULL,
  `camp_place` varchar(45) DEFAULT NULL,
  `hospital_reference` int(11) DEFAULT NULL,
  `login_reference` int(11) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `hospital_reference` (`hospital_reference`),
  KEY `login_reference_idx` (`login_reference`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=latin1;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `camp`
--

LOCK TABLES `camp` WRITE;
/*!40000 ALTER TABLE `camp` DISABLE KEYS */;
INSERT INTO `camp` VALUES (1,'camp name','2023-02-18','contact person','9632587410','fdfdfdfd',1,4);
/*!40000 ALTER TABLE `camp` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `donors`
--

DROP TABLE IF EXISTS `donors`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `donors` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(45) DEFAULT NULL,
  `age` varchar(45) DEFAULT NULL,
  `gender` varchar(45) DEFAULT NULL,
  `phone` varchar(45) DEFAULT NULL,
  `address` varchar(45) DEFAULT NULL,
  `blood_group_reference` int(11) DEFAULT NULL,
  `camp_reference` int(11) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `camp_reference_idx` (`camp_reference`),
  KEY `blood_group_reference_idx` (`blood_group_reference`),
  CONSTRAINT `camp_reference` FOREIGN KEY (`camp_reference`) REFERENCES `camp` (`id`) ON DELETE NO ACTION ON UPDATE NO ACTION
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=latin1;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `donors`
--

LOCK TABLES `donors` WRITE;
/*!40000 ALTER TABLE `donors` DISABLE KEYS */;
INSERT INTO `donors` VALUES (1,'Saniya Iyyappan','33','male','9895748596','address',1,1);
/*!40000 ALTER TABLE `donors` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `hospital_registration`
--

DROP TABLE IF EXISTS `hospital_registration`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `hospital_registration` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `hospital_name` varchar(45) DEFAULT NULL,
  `hospital_director_name` varchar(45) DEFAULT NULL,
  `hospital_contact` varchar(45) DEFAULT NULL,
  `hospital_address` varchar(45) DEFAULT NULL,
  `hospital_email` varchar(45) DEFAULT NULL,
  `login_reference` int(11) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `login_reference_idx` (`login_reference`),
  CONSTRAINT `login_reference` FOREIGN KEY (`login_reference`) REFERENCES `login` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `hospital_registration`
--

LOCK TABLES `hospital_registration` WRITE;
/*!40000 ALTER TABLE `hospital_registration` DISABLE KEYS */;
INSERT INTO `hospital_registration` VALUES (1,'hospital name','praveen p','9864654565','kja address','hospital@gmail.com',2);
/*!40000 ALTER TABLE `hospital_registration` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `login`
--

DROP TABLE IF EXISTS `login`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `login` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `username` varchar(50) DEFAULT NULL,
  `password` varchar(50) DEFAULT NULL,
  `type` varchar(20) DEFAULT NULL,
  `status` varchar(20) DEFAULT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `login`
--

LOCK TABLES `login` WRITE;
/*!40000 ALTER TABLE `login` DISABLE KEYS */;
INSERT INTO `login` VALUES (2,'hospital@gmail.com','password','hospital','accepted'),(3,'admin','admin','admin','accepted'),(4,'fd','password','camp','accepted');
/*!40000 ALTER TABLE `login` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2023-02-18 11:25:13
