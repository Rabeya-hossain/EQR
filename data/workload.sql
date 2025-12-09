-- Session 1: Artist revenue exploration
SELECT a.Name, SUM(il.UnitPrice * il.Quantity) AS Revenue
FROM InvoiceLine il
JOIN Track t ON il.TrackId = t.TrackId
JOIN Album al ON t.AlbumId = al.AlbumId
JOIN Artist a ON al.ArtistId = a.ArtistId
GROUP BY a.Name;

SELECT a.Name, SUM(il.UnitPrice * il.Quantity) AS Revenue
FROM InvoiceLine il
JOIN Track t ON il.TrackId = t.TrackId
JOIN Album al ON t.AlbumId = al.AlbumId
JOIN Artist a ON al.ArtistId = a.ArtistId
WHERE a.Name = 'Taylor'
GROUP BY a.Name;

SELECT a.Name, SUM(il.UnitPrice * il.Quantity) AS Revenue, YEAR(il.InvoiceDate) AS Year
FROM InvoiceLine il
JOIN Track t ON il.TrackId = t.TrackId
JOIN Album al ON t.AlbumId = al.AlbumId
JOIN Artist a ON al.ArtistId = a.ArtistId
WHERE a.Name = 'Taylor'
GROUP BY a.Name, YEAR(il.InvoiceDate);


-- Session 2: Genre-level drill down
SELECT g.Name, SUM(il.UnitPrice * il.Quantity) AS Revenue
FROM InvoiceLine il
JOIN Track t ON il.TrackId = t.TrackId
JOIN Genre g ON t.GenreId = g.GenreId
GROUP BY g.Name;

SELECT g.Name, COUNT(*) AS Tracks
FROM Track t
JOIN Genre g ON t.GenreId = g.GenreId
WHERE g.Name = 'Rock'
GROUP BY g.Name;

SELECT g.Name, YEAR(il.InvoiceDate), SUM(il.UnitPrice * il.Quantity)
FROM InvoiceLine il
JOIN Track t ON il.TrackId = t.TrackId
JOIN Genre g ON t.GenreId = g.GenreId
GROUP BY g.Name, YEAR(il.InvoiceDate);


-- Session 3: Album-level exploration
SELECT al.Title, COUNT(t.TrackId) AS Tracks
FROM Album al
JOIN Track t ON al.AlbumId = t.AlbumId
GROUP BY al.Title;

SELECT al.Title, SUM(il.UnitPrice * il.Quantity) AS Revenue
FROM InvoiceLine il
JOIN Track t ON il.TrackId = t.TrackId
JOIN Album al ON t.AlbumId = al.AlbumId
WHERE al.Title LIKE '%Best%'
GROUP BY al.Title;


-- Session 4: Customer purchasing pattern
SELECT c.FirstName, c.LastName, SUM(il.UnitPrice * il.Quantity)
FROM Customer c
JOIN Invoice i ON c.CustomerId = i.CustomerId
JOIN InvoiceLine il ON i.InvoiceId = il.InvoiceId
GROUP BY c.CustomerId;

SELECT c.FirstName, c.LastName, YEAR(i.InvoiceDate), SUM(il.UnitPrice * il.Quantity)
FROM Customer c
JOIN Invoice i ON c.CustomerId = i.CustomerId
JOIN InvoiceLine il ON i.InvoiceId = il.InvoiceId
GROUP BY c.CustomerId, YEAR(i.InvoiceDate);
