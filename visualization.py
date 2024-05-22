import matplotlib.pyplot as plt
import json
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from geopy.distance import geodesic
import folium
from folium.plugins import HeatMap

#read in location from json
with open("settings.json") as f:
    config = json.load(f)[0]

def twod_map_coords(config):

    data = pd.read_json(config["visualization"]["data"])
    fig = px.scatter_geo(data, 
                         lat="latitude", 
                         lon="longitude", 
                         hover_name='qid',
                         hover_data='text',
                         projection="natural earth", 
                         opacity=0.3
                         )    
    fig.write_html("2d_plot.html")
    fig.show()

def threed_map_coords(config):
    FILENAME_OUT_CSV = config["coords_fetch"]["output_csv_file"]

    lons, lats = [], []

    with open(FILENAME_OUT_CSV) as f:
        for line in f.readlines():
            lon, lat = line.split(',')

            # print(lon, lat)
            lons.append(float(lon))
            lats.append(float(lat))

    print(f"Successful coords: {len(lons)}")

    # if you are passing just one lat and lon, put it within "[]"
    # editing the marker
    fig = go.Figure(go.Scattergeo(lat=lats, lon=lons))
    # this projection_type = 'orthographic is the projection which return 3d globe map'
    fig.update_traces(marker={"opacity": 0.4, 'size': 5, "color": "blue"})
    # layout, exporting html and showing the plot
    fig.update_geos(projection_type="orthographic")
    fig.update_layout(width=800, height=800, margin={
                      "r": 0, "t": 0, "l": 0, "b": 0})
    fig.write_html("3d_plot.html")
    fig.show()

def calculate_distance(latitude, longitude):
    stockholm_coords = (59.3293, 18.0686)  # Coordinates of Stockholm, Sweden
    return geodesic((latitude, longitude), stockholm_coords).kilometers

def get_continent(latitude, longitude):
    continent_bounds = {
        "Europe": {"min_lat": 34.0, "max_lat": 72.0, "min_lon": -25.0, "max_lon": 45.0},
        "Asia": {"min_lat": 1.0, "max_lat": 77.0, "min_lon": 26.0, "max_lon": 180.0},
        "Africa": {"min_lat": -35.0, "max_lat": 37.0, "min_lon": -18.0, "max_lon": 51.0},
        "North America": {"min_lat": 5.0, "max_lat": 83.0, "min_lon": -168.0, "max_lon": -52.0},
        "South America": {"min_lat": -56.0, "max_lat": 13.0, "min_lon": -81.0, "max_lon": -35.0},
        "Australia": {"min_lat": -50.0, "max_lat": -10.0, "min_lon": 113.0, "max_lon": 180.0},
        "Antarctica": {"min_lat": -90.0, "max_lat": -60.0, "min_lon": -180.0, "max_lon": 180.0}
    }
    
    for continent, bounds in continent_bounds.items():
        if (bounds["min_lat"] <= latitude <= bounds["max_lat"] and
            bounds["min_lon"] <= longitude <= bounds["max_lon"]):
            return continent
    return "Unknown"

def evaluate(config):
    with open(config["visualization"]["data"], 'r', encoding='utf-8') as file:
        data = json.load(file)
    
    df = pd.DataFrame(data)
    
    df['distance_to_sweden'] = df.apply(lambda row: calculate_distance(row['latitude'], row['longitude']), axis=1)
    df['continent'] = df.apply(lambda row: get_continent(row['latitude'], row['longitude']), axis=1)
    
    # Calculate metrics
    std_distance = df['distance_to_sweden'].std()
    median_distance = df['distance_to_sweden'].median()
    num_entries = len(df)
    continent_distribution = df['continent'].value_counts()
    
    #distances
    plt.figure(figsize=(10, 6))
    plt.hist(df['distance_to_sweden'], bins=20, color='blue', edgecolor='black')
    plt.title(f'Distances to Sweden')
    plt.xlabel('Distance (km)')
    plt.ylabel('Frequency')
    plt.grid(True)
    plt.show()
    
    #pie chart
    plt.figure(figsize=(10, 6))
    continent_distribution.plot(kind='pie', autopct='%1.1f%%', startangle=90, cmap='tab20')
    plt.title(f'Continent Distribution')
    plt.ylabel('')
    plt.show()
    
    #heatmap
    map_center = [59.3293, 18.0686]  # Center map on Stockholm
    heatmap = folium.Map(location=map_center, zoom_start=2)
    heat_data = [[row['latitude'], row['longitude']] for index, row in df.iterrows()]
    HeatMap(heat_data).add_to(heatmap)
    heatmap.save("heatmap.html")
    
    #metrics
    print(f"Evaluation Metrics:")
    print(f"  Number of Entries: {num_entries}")
    print(f"  Standard Deviation of Distances: {std_distance:.2f} km")
    print(f"  Median Distance to Sweden: {median_distance:.2f} km")
    print(f"  Continent Distribution:\n{continent_distribution}")

twod_map_coords(config)
evaluate(config)