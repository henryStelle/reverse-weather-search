import pandas as pd
from concurrent.futures import ProcessPoolExecutor
import os

# goal search the historical data for a location that matches the given criteria
# and return the name of the station and the latitude and longitude of the station

def process_station_data(filename: str):
    year = os.path.normpath(filename).split(os.sep)[-2]
    start=f"{year}-04-27"
    end=f"{year}-05-25"

    lower_temp = 40 # degrees Fahrenheit (5 degrees Celsius)
    upper_temp = 60 # degrees Fahrenheit (21 degrees Celsius)

    matches = 0
    station_name = ""
    station_id = ""
    latitude = 0.0
    longitude = 0.0

    for chunk in pd.read_csv(filename, chunksize=1000):
        for index, row in chunk.iterrows():
            station_id = row['STATION']
            station_name = row['NAME']
            latitude = row['LATITUDE']
            longitude = row['LONGITUDE']
            date = row['DATE']
            mean_temp = row['TEMP']
            max_temp = row['MAX']

            # Convert max temp might be missing, if so, it is set to 9999.9
            max_ok = max_temp > 9999 or max_temp < upper_temp

            if date > end:
                break  # no need to check further, data is sorted by date

            if start <= date <= end and lower_temp <= mean_temp <= upper_temp and max_ok:
                matches += 1

    return {"station_name": station_name, "latitude": latitude, "longitude": longitude, "matches": matches, "year": year, "station_id": station_id}


def process_file(filename):
    return process_station_data(filename)

if __name__ == "__main__":
    # from 2021 to 2025
    directories = [os.path.join(os.getcwd(), y) for y in ['2021', '2022', '2023', '2024', '2025']]

    # station id > array of matching results with count > 14
    matches = dict()


    # get all the files in the directory with complete paths (not relative paths)
    files = [os.path.join(directory, f) for directory in directories for f in os.listdir(directory) if f.endswith('.csv')]

    print(f"Found {len(files)} files to process.")

    with ProcessPoolExecutor() as executor:
        # returns an iterable of results
        results = executor.map(process_file, files)
        for idx, result in enumerate(results):
            if result["matches"] > 14:  # only add if 2 weeks of matches found
                station_id = result["station_id"]
                if station_id not in matches:
                    matches[station_id] = []
                matches[station_id].append(result)
            # print every 5 percent
            if idx % (len(files) // 100) == 0:
                print(f"Processed {idx} files...")
                

    print(f"Found processing complete...")
    print(f"Found {len(matches)} stations with more than 14 matches.")

    # save the results to a file
    output_file = 'matching_stations.csv'
    matched_all_year = 0
    with open(output_file, 'w') as f:
        f.write("Station Name,Latitude,Longitude,Date\n")
        for station in matches:
            # only take it if there are matches for all years
            if len(matches[station]) == len(directories):
                # print data once
                matched_all_year += 1
                result = matches[station][0]
                f.write(f"{result['station_id']},{result['latitude']},{result['longitude']}\n")

    print(f"Found {matched_all_year} stations with matches for all years.")

    # write json blob of the matches
    import json
    with open('matches.json', 'w') as f:
        json.dump(matches, f)