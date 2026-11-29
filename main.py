import sqlite3
import matplotlib.pyplot as plt
import datetime as dt

def basicStats(): # Basic Stats Output
    # Connecting to the database
    dbConn = sqlite3.connect("chicago-traffic-cameras.db")
    dbCursor = dbConn.cursor()

    # Red Light Camera Count
    redLightCamCount = "SELECT COUNT(*) FROM RedCameras"
    dbCursor.execute(redLightCamCount)
    redLightCamCount = dbCursor.fetchone()[0]

    # Speed Camera Count
    speedCameraCount = "SELECT COUNT(*) FROM SpeedCameras"
    dbCursor.execute(speedCameraCount)
    speedCameraCount = dbCursor.fetchone()[0]

    # Red Light Camera Violation Entries
    redLightVioEntries = "SELECT COUNT(*) FROM RedViolations"
    dbCursor.execute(redLightVioEntries)
    redLightVioEntries = dbCursor.fetchone()[0]

    # Speed Camera Violation Entries
    speedCamVioEntries = "SELECT COUNT(*) FROM SpeedViolations"
    dbCursor.execute(speedCamVioEntries)
    speedCamVioEntries = dbCursor.fetchone()[0]
    
    # Min / Max Date
    date = "SELECT Max(Violation_Date), Min(Violation_Date) FROM RedViolations"
    dbCursor.execute(date)
    maxDate, minDate = dbCursor.fetchone()

    # Total Red Light Violations 
    totalRedVio = "SELECT Sum(Num_Violations) FROM RedViolations"
    dbCursor.execute(totalRedVio)
    totalRedVio = dbCursor.fetchone()[0]

    # Total Speed Violations
    totalSpeedVio = "SELECT Sum(Num_Violations) FROM SpeedViolations"
    dbCursor.execute(totalSpeedVio)
    totalSpeedVio = dbCursor.fetchone()[0]


    # Printing Out Stats
    print("Project 2: Chicago Traffic Camera Analysis")
    print("CS 341, Fall 2026\n")
    print("This application allows you to analyze various")
    print("aspects of the Chicago traffic camera database.\n")

    # Printing Out Database Stats
    print("General Statistics:")
    print(f"  Number of Red Light Cameras: {redLightCamCount}")
    print(f"  Number of Speed Cameras: {speedCameraCount}")
    print(f"  Number of Red Light Camera Violation Entries: {redLightVioEntries:,}")
    print(f"  Number of Speed Camera Violation Entries: {speedCamVioEntries:,}")
    print(f"  Range of Dates in the Database: {minDate} - {maxDate}")
    print(f"  Total Number of Red Light Camera Violations: {totalRedVio:,}")
    print(f"  Total Number of Speed Camera Violations: {totalSpeedVio:,}\n")


    # Closing the database connection
    dbCursor.close()
    dbConn.close()

def commandOptions(): # List of commands & User Input
    # List of options
    print("Select a menu option:")
    print(" 1. Find an intersection by name")
    print(" 2. Find all cameras at an intersection")
    print(" 3. Percentage of violations for a specific date")
    print(" 4. Number of cameras at each intersection")
    print(" 5. Number of violations at each intersection, given a year")
    print(" 6. Number of violations by year, given a camera ID")
    print(" 7. Number of violations by month, given a camera ID and year")
    print(" 8. Compare the number of red light and speed violations, given a year")
    print(" 9. Find cameras located on a street")
    print("or x to exit the program.")

    # Getting User Input
    userInput = input("Your choice --> ")

    # Determining if program should continue to a command, error, or exiting 
    if(userInput == "x"):
        print("\nExiting program.")
        return False

    if userInput not in "123456789":
        print("\nError, unknown command, try again...\n")
        return True
    else:
        runningCommands(userInput)
        return True

def commandOne(): # Outputs ID & Name of each intersection based on input (SQL wildcards _ and % are allowed)
    # Grab User Input
    userInput = input(f"\nEnter the name of the intersection to find (wildcards _ and % allowed): ")

    # Connect to database shenanigans
    dbConn = sqlite3.connect("chicago-traffic-cameras.db")
    dbCursor = dbConn.cursor()

    # SQL Query
    allIntersections = "SELECT Intersection_ID, Intersection FROM Intersections WHERE Intersection LIKE ? ORDER BY Intersection ASC"
    dbCursor.execute(allIntersections, [userInput])
    allIntersectionsResult = dbCursor.fetchall()

    # Printing out information gotten from query
    if(len(allIntersectionsResult) == 0):
        print(f"\nNo intersections matching that name were found.")
    else:
        print() # To match whitespace on autograder
        for intersection in allIntersectionsResult:
            intersectionID = intersection[0]
            intersectionName = intersection[1]
            print(f"{intersectionID} : {intersectionName}")

    print() # To match whitespace on autograder

    dbCursor.close()
    dbConn.close()

def commandTwo(): # Given name of an intersection, find all the cameras (red / speed) at that location + address

    userInput = input("\nEnter the name of the intersection (no wildcards allowed): ")

    dbConn = sqlite3.connect("chicago-traffic-cameras.db")
    dbCursor = dbConn.cursor()

    # Query For Red Camera ID / Address
    redCamera = """
    SELECT Camera_ID, Address FROM RedCameras
    INNER JOIN Intersections ON Intersections.Intersection_ID = RedCameras.Intersection_ID
    WHERE Intersection = ?
    GROUP BY Camera_ID
    ORDER BY Camera_ID ASC
    """
    dbCursor.execute(redCamera, [userInput])
    redCameraResult = dbCursor.fetchall()

    speedCamera = """
    SELECT Camera_ID, Address FROM SpeedCameras
    INNER JOIN Intersections ON Intersections.Intersection_ID = SpeedCameras.Intersection_ID
    WHERE Intersection = ?
    GROUP BY Camera_ID
    ORDER BY Camera_ID ASC
    """
    dbCursor.execute(speedCamera, [userInput])
    speedcameraResult = dbCursor.fetchall()

    if(len(redCameraResult) == 0):
        print("\nNo red light cameras found at that intersection.")
    else:
        print("\nRed Light Cameras:")
        for redLightCamera in redCameraResult:
            redCameraID = redLightCamera[0]
            redCameraAddress = redLightCamera[1]
            print(f" {redCameraID} : {redCameraAddress}")

    if(len(speedcameraResult) == 0):
        print("\nNo speed cameras found at that intersection.")
    else:
        print("\nSpeed Cameras:")
        for speedCameras in speedcameraResult:
            speedCameraID = speedCameras[0]
            speedCameraAddress = speedCameras[1]
            print(f" {speedCameraID} : {speedCameraAddress}")

    print()
    dbCursor.close()
    dbConn.close()

def commandThree():

    userInput = input("\nEnter the date that you would like to look at (format should be YYYY-MM-DD): ")

    dbConn = sqlite3.connect("chicago-traffic-cameras.db")
    dbCursor = dbConn.cursor()

    # Query
    redViolations = "SELECT SUM(Num_Violations) FROM RedViolations WHERE Violation_Date = ?"
    dbCursor.execute(redViolations, [userInput])
    redViolations = dbCursor.fetchone()

    speedViolations = "SELECT SUM(Num_Violations) FROM SpeedViolations WHERE Violation_Date = ?"
    dbCursor.execute(speedViolations, [userInput])
    speedViolations = dbCursor.fetchone()

    if(redViolations[0] is None and speedViolations[0] is None):
        print("\nNo violations on record for that date.\n")
    elif(len(redViolations) >= 1):
        totalViolations = int(redViolations[0]) + int(speedViolations[0])
        percentRed = (int(redViolations[0]) / totalViolations) * 100
        percentSpeed = (int(speedViolations[0]) / totalViolations) * 100

        print(f"\nNumber of Red Light Violations: {redViolations[0]:,} ({percentRed:.3f}%)")
        print(f"Number of Speed Violations: {speedViolations[0]:,} ({percentSpeed:.3f}%)")
        print(f"Total Number of Violations: {totalViolations:,}\n")

    dbCursor.close()
    dbConn.close()

def commandFour():

    dbConn = sqlite3.connect("chicago-traffic-cameras.db")
    dbCursor = dbConn.cursor()

    # Red Cameras - Intersection, Intersection ID, Number Of Cameras Per Intersection, Total Cameras
    redCameras = """
    SELECT Intersection, Intersections.Intersection_ID, Count(RedCameras.Camera_ID) as totalPerIntersection,
    (SELECT Count(*) FROM RedCameras)
    FROM RedCameras
    INNER JOIN Intersections ON Intersections.Intersection_ID = RedCameras.Intersection_ID
    Group By Intersection
    Order By totalPerIntersection DESC, Intersections.Intersection_ID DESC
    """
    dbCursor.execute(redCameras)
    redCameras = dbCursor.fetchall()

    # Speed Cameras - Intersection, Intersection ID, Number Of Cameras Per Intersection, Total Cameras
    speedCameras = """
    SELECT Intersection, Intersections.Intersection_ID, Count(SpeedCameras.Camera_ID) as totalPerIntersection,
    (SELECT Count(*) FROM SpeedCameras)
    FROM SpeedCameras
    INNER JOIN Intersections ON Intersections.Intersection_ID = SpeedCameras.Intersection_ID
    Group By Intersection
    Order By totalPerIntersection DESC, Intersections.Intersection_ID DESC
    """
    dbCursor.execute(speedCameras)
    speedCameras = dbCursor.fetchall()

    # Red Light Cameras 
    print("\nNumber of Red Light Cameras at Each Intersection")
    for redCam in redCameras:
        intersectionName = redCam[0]
        intersectionID = redCam[1]
        numCam = redCam[2]
        totalCam = redCam[3]
        percentage = (int(numCam) / int(totalCam)) * 100
        print(f" {intersectionName} ({intersectionID}) : {numCam} ({percentage:.3f}%)")

    # Speed Cameras
    print("\nNumber of Speed Cameras at Each Intersection")
    for speedCam in speedCameras:
        intersectionName = speedCam[0]
        intersectionID = speedCam[1]
        numCam = speedCam[2]
        totalCam = speedCam[3]
        percentage = (int(numCam) / int(totalCam)) * 100
        print(f" {intersectionName} ({intersectionID}) : {numCam} ({percentage:.3f}%)")

    print()
    dbCursor.close()
    dbConn.close()

def commandFive():

    dbConn = sqlite3.connect("chicago-traffic-cameras.db")
    dbCursor = dbConn.cursor()

    userInput = input("\nEnter the year that you would like to analyze: ")
    print()

    # Intersection, Intersection_ID, Violations Per Intersection, TotalViolations For Year
    redCameras = """
    SELECT Intersection, Intersections.Intersection_ID, SUM(Num_Violations) as Violations,
    (SELECT SUM(Num_Violations) FROM RedViolations WHERE STRFTIME('%Y', Violation_Date) = ?) 
    FROM RedViolations
    INNER JOIN RedCameras ON RedCameras.Camera_ID = RedViolations.Camera_ID
    INNER JOIN Intersections ON Intersections.Intersection_ID = RedCameras.Intersection_ID
    WHERE STRFTIME('%Y', Violation_Date) = ?
    GROUP BY Intersection
    ORDER BY Violations DESC, Intersections.Intersection_ID DESC
    """
    dbCursor.execute(redCameras, [userInput, userInput])
    redCameras = dbCursor.fetchall()

    # Intersection, Intersection_ID, Violations Per Intersection, TotalViolations For Year
    speedCameras = """
    SELECT Intersection, Intersections.Intersection_ID, SUM(Num_Violations) as Violations,
    (SELECT SUM(Num_Violations) FROM SpeedViolations WHERE STRFTIME('%Y', Violation_Date) = ?)
    FROM SpeedViolations
    INNER JOIN SpeedCameras ON SpeedCameras.Camera_ID = SpeedViolations.Camera_ID
    INNER JOIN Intersections ON Intersections.Intersection_ID = SpeedCameras.Intersection_ID
    WHERE STRFTIME('%Y', Violation_Date) = ?
    GROUP By Intersection
    ORDER BY Violations DESC, Intersections.Intersection_ID DESC
    """
    dbCursor.execute(speedCameras, [userInput, userInput])
    speedCameras = dbCursor.fetchall()

    print(f"\nNumber of Red Light Violations at Each Intersection for {userInput}")
    if(len(redCameras) == 0):
        print("No red light violations on record for that year.")
    else:
        for redCam in redCameras:
            intersection = redCam[0]
            intersectionID = redCam[1]
            vioIntersection = redCam[2]
            totalVioYear = redCam[3]
            percentage = (int(vioIntersection) / int(totalVioYear)) * 100
            print(f"  {intersection} ({intersectionID}) : {vioIntersection:,} ({percentage:.3f}%)")
        print(f"Total Red Light Violations in {userInput} : {totalVioYear:,}") 

    print(f"\nNumber of Speed Violations at Each Intersection for {userInput}")
    if(len(speedCameras) == 0):
        print("No speed violations on record for that year.")
    else:
        for speedCam in speedCameras:
            intersection = speedCam[0]
            intersectionID = speedCam[1]
            vioIntersection = speedCam[2]
            totalVioYear = speedCam[3]
            percentage = (int(vioIntersection) / int(totalVioYear)) * 100
            print(f"  {intersection} ({intersectionID}) : {vioIntersection:,} ({percentage:.3f}%)")
        print(f"Total Speed Violations in {userInput} : {totalVioYear:,}")

    print()
    dbCursor.close()
    dbConn.close()

def commandSix():

    userInput = input("\nEnter a camera ID: ")

    dbConn = sqlite3.connect("chicago-traffic-cameras.db")
    dbCursor = dbConn.cursor()

    redCameras = """
    SELECT STRFTIME('%Y', Violation_Date) as Year, SUM(Num_Violations)
    FROM RedViolations
    WHERE Camera_ID = ?
    GROUP BY Year
    ORDER BY Year Asc
    """
    dbCursor.execute(redCameras, [userInput])
    redCameras = dbCursor.fetchall()

    speedCameras = """
    SELECT STRFTIME('%Y', Violation_Date) as Year, SUM(Num_Violations)
    FROM SpeedViolations
    WHERE Camera_ID = ?
    GROUP BY Year
    ORDER BY Year Asc
    """
    dbCursor.execute(speedCameras, [userInput])
    speedCameras = dbCursor.fetchall()

    if(len(redCameras) != 0):
        print(f"\nYearly Violations for Camera {userInput}")
        for redCam in redCameras:
            date = redCam[0]
            violations = redCam[1]
            print(f"{date} : {violations:,}")

        userPlotInput = input("\nPlot? (y/n) ")
        if(userPlotInput == 'y'):
            plotCommandSix(redCameras, userInput)

    elif(len(speedCameras) != 0):
        print(f"\nYearly Violations for Camera {userInput}")
        for speedCam in speedCameras:
            date = speedCam[0]
            violations = speedCam[1]
            print(f"{date} : {violations:,}")

        userPlotInput = input("\nPlot? (y/n) ")
        if(userPlotInput == 'y'):
            plotCommandSix(redCameras, userInput)
        
    else:
        print(f"\nNo cameras matching that ID were found in the database.")

    print()
    dbCursor.close()
    dbConn.close()

def plotCommandSix(results, cameraID): # Takes in a list of tuples, which is the SQL Query From Command Six (year, violations)
    years = []
    violations = []

    for data in results:
        yearData = data[0]
        violationsData = data[1]

        years.append(yearData)
        violations.append(violationsData)

    plt.plot(years, violations)
    plt.title(f"Yearly Violations for Camera {cameraID}")
    plt.xlabel("Year")
    plt.ylabel("Number of Violations")
    plt.show()

def commandSeven():
    cameraUserInput = input("\nEnter a camera ID: ")
    dbConn = sqlite3.connect("chicago-traffic-cameras.db")
    dbCursor = dbConn.cursor()

    # Checking What Kind Of Camera The User Inputted
    isRedCamera = """
    SELECT Address FROM RedCameras WHERE Camera_ID = ?
    """
    dbCursor.execute(isRedCamera, [cameraUserInput])
    isRedCamera = dbCursor.fetchall()

    isSpeedCamera = """
    SELECT Address FROM SpeedCameras WHERE Camera_ID = ?
    """
    dbCursor.execute(isSpeedCamera, [cameraUserInput])
    isSpeedCamera = dbCursor.fetchall()

    # Printing Out Information
    if(len(isRedCamera) != 0):
        yearInput = input("\nEnter a year: ")

        redQuery = """
        SELECT STRFTIME('%m', Violation_Date) as Month, STRFTIME('%Y', Violation_Date) as Year, SUM(Num_Violations)
        FROM RedViolations
        WHERE Camera_ID = ? AND STRFTIME('%Y', Violation_Date) = ?
        GROUP BY Month
        ORDER By Month ASC
        """
        dbCursor.execute(redQuery, [cameraUserInput, yearInput])
        redQuery = dbCursor.fetchall()

        print(f"\nMonthly Violations for Camera {cameraUserInput} in {yearInput}")
        for redInfo in redQuery:
            month = redInfo[0]
            year = redInfo[1]
            violations = redInfo[2]
            print(f"{month}/{year} : {violations:,}")

        plotInput = input("\nPlot? (y/n) ")
        if(plotInput == 'y'):
            plotCommandSeven(redQuery, cameraUserInput, yearInput)
    elif(len(isSpeedCamera) != 0):
        yearInput = input("\nEnter a year: ")

        speedQuery = """
        SELECT STRFTIME('%m', Violation_Date) as Month, STRFTIME('%Y', Violation_Date) as Year, SUM(Num_Violations)
        FROM SpeedViolations
        WHERE Camera_ID = ? AND STRFTIME('%Y', Violation_Date) = ?
        GROUP BY Month
        ORDER BY Month ASC
        """
        dbCursor.execute(speedQuery, [cameraUserInput, yearInput])
        speedQuery = dbCursor.fetchall()

        print(f"\nMonthly Violations for Camera {cameraUserInput} in {yearInput}")
        for speedInfo in speedQuery:
            month = speedInfo[0]
            year = speedInfo[1]
            violations = speedInfo[2]
            print(f"{month}/{year} : {violations:,}")

        plotInput = input("\nPlot? (y/n) ")
        if(plotInput == 'y'):
            plotCommandSeven(speedQuery, cameraUserInput, yearInput)
    else:
        print(f"\nNo cameras matching that ID were found in the database.")

    print()
    dbCursor.close()
    dbConn.close()

def plotCommandSeven(cameraInfo, cameraID, year): # cameraInfo = (Month, Year, Violations) From Query
    month = []
    violations = []

    for data in cameraInfo:
        monthData = data[0]
        violationData = data[2]

        month.append(monthData)
        violations.append(violationData)

    plt.plot(month, violations)
    plt.title(f"Monthly Violations for Camera {cameraID} ({year})")
    plt.xlabel("Month")
    plt.ylabel("Number of Violations")
    plt.show()

def commandEight():

    userInput = input("\nEnter a year: ")

    dbConn = sqlite3.connect("chicago-traffic-cameras.db")
    dbCursor = dbConn.cursor()

    # Both Queries are (Date, Violation) = [0, 1] index
    redLightViolations = """ 
    SELECT Violation_Date, Sum(Num_Violations)
    FROM RedViolations
    WHERE STRFTIME('%Y', Violation_Date) = ?
    GROUP BY Violation_Date
    Order BY Violation_Date ASC
    """
    dbCursor.execute(redLightViolations, [userInput])
    redLightViolations = dbCursor.fetchall()

    speedViolations = """
    SELECT Violation_Date, Sum(Num_Violations)
    FROM SpeedViolations
    WHERE STRFTIME('%Y', Violation_Date) = ?
    GROUP BY Violation_Date
    ORDER BY Violation_Date ASC
    """
    dbCursor.execute(speedViolations, [userInput])
    speedViolations = dbCursor.fetchall()

    if(len(redLightViolations) == 0 and len(speedViolations) == 0):
        print("\nRed Light Violations:")
        print("Speed Violations:")

        plotInput = input("\nPlot? (y/n) ")
        if(plotInput == 'y'):
            plotCommandEight(redLightViolations, speedViolations, userInput)
    else: 
        print("\nRed Light Violations:")
        for redCam in redLightViolations[:5]: 
            print(f"{redCam[0]} {redCam[1]}")
        for redCam in redLightViolations[-5:]:
            print(f"{redCam[0]} {redCam[1]}")

        print("Speed Violations:")
        for speedCam in speedViolations[:5]:
            print(f"{speedCam[0]} {speedCam[1]}")
        for speedCam in speedViolations[-5:]:
            print(f"{speedCam[0]} {speedCam[1]}")

        plotInput = input("\nPlot? (y/n) ")

        if(plotInput == 'y'):
            plotCommandEight(redLightViolations, speedViolations, userInput)

    print()
    dbCursor.close()
    dbConn.close()

def plotCommandEight(redCameraData, speedCameraData, year):
    startOfYear = dt.datetime(int(year), 1, 1)
    endOfYear = dt.datetime(int(year) + 1, 1, 1)

    # X-Axis
    day = []

    # Y-Axis
    redViolation = []
    speedViolation = []

    currentDay = startOfYear
    while currentDay < endOfYear:
        redViolation.append(0)
        speedViolation.append(0)
        day.append((currentDay - startOfYear).days)

        currentDay += dt.timedelta(days = 1)

    for data in redCameraData:
        databaseDate = data[0]
        violations = data[1]

        currentDate = dt.datetime.strptime(databaseDate, "%Y-%m-%d") # creates datetime object from a string
        index = (currentDate - startOfYear).days

        redViolation[index] = violations

    for data in speedCameraData:
        databaseDate = data[0]
        violations = data[1]

        currentDate = dt.datetime.strptime(databaseDate, "%Y-%m-%d")
        index = (currentDate - startOfYear).days

        speedViolation[index] = violations

    plt.plot(day, redViolation, color = "red")
    plt.plot(day, speedViolation, color = "orange")
    plt.title(f"Violations Each Day of {year}")
    plt.xlabel("Day")
    plt.ylabel("Number of Violations")
    plt.legend(["Red Light", "Speed"])
    plt.show()

def commandNine():

    userInput = input("\nEnter a street name: ")
    queryInput = "%" + userInput + "%"

    dbConn = sqlite3.connect("chicago-traffic-cameras.db")
    dbCursor = dbConn.cursor()

    redCameras = """
    SELECT Camera_ID, Address, Latitude, Longitude
    FROM RedCameras
    WHERE Address LIKE ?
    Group BY Camera_ID
    Order BY Camera_ID ASC
    """
    dbCursor.execute(redCameras, [queryInput])
    redCameras = dbCursor.fetchall()

    speedCameras = """
    SELECT Camera_ID, Address, Latitude, Longitude
    FROM SpeedCameras
    WHERE Address LIKE ?
    GROUP BY Camera_ID
    ORDER BY Camera_ID ASC
    """
    dbCursor.execute(speedCameras, [queryInput])
    speedCameras = dbCursor.fetchall()

    if(len(redCameras) == 0 and len(speedCameras) == 0):
        print("\nThere are no cameras located on that street.")
    else:
        print(f"\nList of Cameras Located on Street: {userInput}")
        print("  Red Light Cameras:")
        if(len(redCameras) != 0):
            for redCam in redCameras:
                cameraID = redCam[0]
                address = redCam[1]
                latitude = redCam[2]
                longitude = redCam[3]
                print(f"     {cameraID} : {address} ({latitude}, {longitude})")
        print("  Speed Cameras:")
        if(len(speedCameras) != 0):
            for speedCam in speedCameras:
                cameraID = speedCam[0]
                address = speedCam[1]
                latitude = speedCam[2]
                longitude = speedCam[3]
                print(f"     {cameraID} : {address} ({latitude}, {longitude})")

        plotInput = input("\nPlot? (y/n) ")

        if(plotInput == "y"):
            plotCommandNine(redCameras, speedCameras, userInput)

    print()
    dbCursor.close()
    dbConn.close()

def plotCommandNine(redCameraData, speedCameraData, streetName):

    x = []
    y = []

    for redData in redCameraData:
        latitude, longitude = redData[2], redData[3]
        x.append(longitude)
        y.append(latitude)

    for speedData in speedCameraData:
        latitude, longitude = speedData[2], speedData[3]
        x.append(longitude)
        y.append(latitude)

    image = plt.imread("chicago.png")
    xydims = [-87.9277, -87.5569, 41.7012, 42.0868]
    plt.imshow(image, extent=xydims)
    plt.title(f"Cameras on Street: {streetName}")

    plt.plot(x,y)

    for redCam in redCameraData:
        plt.annotate(redCam[0], (redCam[3], redCam[2]), color = "red")

    for speedCam in speedCameraData:
        plt.annotate(speedCam[0], (speedCam[3], speedCam[2]), color = "orange") 

    plt.show()

## TO DO IMPLEMENT COMMANDS ------------------------------------------------
def runningCommands(userInput):
    if userInput == "1":
        commandOne()
    elif userInput == "2":
        commandTwo()
    elif userInput == "3":
        commandThree()
    elif userInput == "4":
        commandFour()
    elif userInput == "5":
        commandFive()
    elif userInput == "6":
        commandSix()
    elif userInput == "7":
        commandSeven()
    elif userInput == "8":
        commandEight()
    elif userInput == "9":
        commandNine()

def main():
    stillGoing = True
    basicStats()

    while(stillGoing):
        stillGoing = commandOptions()

if __name__ == "__main__":
    main()