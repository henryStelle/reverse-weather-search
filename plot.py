from mpl_toolkits.basemap import Basemap
import matplotlib.pyplot as plt
import numpy as np

map = Basemap(projection='moll',lon_0=0,resolution='c')
map.drawcoastlines()
map.fillcontinents(color='lightgray',lake_color='white')

# draw parallels and meridians.
map.drawparallels(np.arange(-90.,120.,30.))
map.drawmeridians(np.arange(0.,420.,60.))
map.drawmapboundary(fill_color='white') 

# load station data, the second and third columns are longitude and latitude
lats = []
lons = []

# with open('stations.txt', 'r') as f:
#     for line in f:
#         parts = line.split(maxsplit=3)
#         lat = parts[1]
#         lon = parts[2]
#         lats.append(float(lat))
#         lons.append(float(lon))

with open('matching_stations.csv', 'r') as f:
    next(f)  # skip header
    for line in f:
        parts = line.strip().split(',')
        if len(parts) >= 3:
            lat = float(parts[1])
            lon = float(parts[2])
            lats.append(lat)
            lons.append(lon)

x, y = map(lons, lats)
map.scatter(x, y, marker='o', color='green', zorder=5)

plt.title("Mollweide Projection")
plt.show()

# export the plot to a file
# plt.savefig('good_weather.png', dpi=300, bbox_inches='tight')

# conclusion: we have good global coverage of stations