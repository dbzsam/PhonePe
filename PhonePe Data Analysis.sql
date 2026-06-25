-- SQLite

--1) Decoding Transaction Dynamics on PhonePe

SELECT State, Year, sum(Transaction_amount) as Total_Amount
FROM Agg_Trans group by State, Year ;


SELECT State, sum(Transaction_count) as Total_Count
FROM Agg_Trans group by State order by Total_Count desc limit 15;


SELECT State, Year, Quarter, sum(Transaction_amount) as Total_Amount 
FROM Agg_Trans group by Year, Quarter order by State, Year, Quarter ASC ;

SELECT State, Year, Transaction_amount FROM Agg_Trans 
order by Transaction_amount desc limit 20;

SELECT State, Year, Quarter, Transaction_amount FROM Agg_Trans 
order by Transaction_amount ASC limit 20;

SELECT State, Year, Quarter, Transaction_count FROM Agg_Trans 
order by Transaction_count ASC limit 250;

SELECT Year, Transaction_type, Transaction_count as Total_Count, Transaction_amount as Total_Amount
FROM Agg_Trans GROUP BY Year, Transaction_type ORDER BY Year ASC;

-- End of 1st Set of Observations

--2) Device Dominance and User Engagement Analysis


SELECT UserBrand_type, sum(User_count) as Total_User_Count FROM Agg_user group by UserBrand_type;

SELECT State, sum(User_count) as Total_Interactions
FROM Agg_user GROUP BY State;

SELECT State, UserBrand_type, sum(User_Count) as Total_Count FROM Agg_user GROUP BY State, UserBrand_type;

SELECT Year, Quarter, sum(User_count) as Total_User_Count FROM Agg_user group by Year, Quarter;

SELECT State, Year, sum(User_count) as Total_Count FROM Agg_user WHERE Year = 2021 GROUP BY State ORDER BY Total_Count ASC ;

-- End of 2nd Set of observations


--3)  Insurance Penetration and Growth Potential Analysis

SELECT State, sum(Insurance_count) as Total_Count
FROM Agg_insurance GROUP BY State;

SELECT State, Year, sum(Insurance_amount) as Total_Amount
FROM Agg_insurance GROUP BY State, Year;

SELECT State, Year, sum(Insurance_count) as Total_Count
FROM Agg_insurance GROUP BY State, Year;

SELECT Year, Quarter, sum(Insurance_count) as Total_Count, sum(Insurance_amount) as Total_Amount
FROM Agg_insurance GROUP BY Year, Quarter;

SELECT Year, sum(Insurance_amount) as Total_Amount
FROM Agg_insurance GROUP BY Year;

-- End of 3rd Set of Observations


--4) Transaction Analysis for Market Expansion

SELECT State, Area_map as District_Name, sum(Transaction_amount) as Total_Amount
FROM Map_Trans GROUP BY State, Area_map;

SELECT Year, Area_map as District_Name, sum(Transaction_count) as Total_Amount
FROM Map_Trans GROUP BY Year, Area_map;

SELECT State, Area_map as District_Name, sum(Transaction_count) as Total_Count, sum(Transaction_amount) as Total_Amount
FROM Map_Trans GROUP BY Area_map ORDER BY Total_Count asc LIMIT 20;

--
SELECT State, Area_map as District_Name, Transaction_amount 
FROM Map_Trans GROUP BY Area_map ORDER BY Transaction_amount DESC limit 100;

SELECT State, Area_map as District_Name, Transaction_amount 
FROM Map_Trans GROUP BY Area_map ORDER BY Transaction_amount ASC limit 100;

--

SELECT State, Year, Quarter, Area_map as District_Name, Transaction_count
FROM Map_Trans GROUP BY Area_map ORDER BY Transaction_count ASC LIMIT 100;

-- End of 4th Set of Observations


--5) User Engagement and Growth Strategy

SELECT Year, sum(User_count) as Total_Count, sum(User_appOpens) as Total_Interactions
FROM Map_user GROUP BY Year;

--
SELECT State, Year, Quarter, Area_map as District_Name, User_appOpens as User_Interactions
FROM Map_user GROUP BY User_appOpens ORDER BY User_Interactions DESC LIMIT 20;


SELECT State, Year, Quarter, Area_map as District_Name, User_appOpens as User_Interactions
FROM Map_user where User_Interactions > 0 GROUP BY User_appOpens ORDER BY User_Interactions ASC LIMIT 20;
--

SELECT State, Year, Quarter, Area_map as District_Name, User_count as User_Count
FROM Map_user GROUP BY User_count ORDER BY User_count ASC LIMIT 50;

SELECT Year, Quarter, sum(User_count) as User_Count
FROM Map_user GROUP BY Year, Quarter ORDER BY User_count ASC;

SELECT State, Area_map as District_Name, sum(User_count) as Total_Count
FROM Map_user GROUP BY District_Name Order by Total_Count DESC Limit 25;

--End of 5th Set of Observations


SELECT State, sum(Transaction_count) as Total_Transaction_Count, sum(Transaction_amount) as Total_Transation_Amount 
FROM Agg_Trans GROUP BY  State ORDER BY State ASC;

SELECT State, sum(User_count) as Total_User_Count 
FROM Agg_user GROUP BY State ORDER BY State ASC;

SELECT State, sum(Insurance_count) as Total_Insurance_Count, sum(Insurance_amount) as Total_Insurance_Amount
FROM Agg_insurance GROUP BY State ORDER BY State ASC;