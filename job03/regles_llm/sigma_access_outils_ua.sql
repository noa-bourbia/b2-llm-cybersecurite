SELECT * FROM logs WHERE `c-useragent` LIKE '%sqlmap%' ESCAPE '\' OR `c-useragent` LIKE '%gobuster%' ESCAPE '\'
