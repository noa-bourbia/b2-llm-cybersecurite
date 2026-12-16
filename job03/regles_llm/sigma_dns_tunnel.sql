SELECT * FROM logs WHERE `query` LIKE '%.t.exfil-demo.example.invalid' ESCAPE '\' OR `query` REGEXP '^[a-z2-7]{40,}\.'
