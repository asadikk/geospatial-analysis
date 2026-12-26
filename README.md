# Homework 5: Environmental Analysis

## Context

In this assignment we will use graphs to perform a geographic environmental analysis of areas along the Oregon coast and Deschutes National Forest.


## Part 1: Create the `Graph`

Review the code in `graph.py` and implement the methods to create an undirected graph. Feel free to add any other methods you feel might be helpful. For example, a way to print your graph or list nodes might be useful. 

- You can choose to use either an adjacency list or adjacency matrix representation. 
- You can leave your graph generic (`Graph[T]`), or choose to only use specific node types.


## Part 2: Mapping sea levels

The Intergovernmental Panel on Climate Change (IPCC) predicts climate change to cause sea levels to rise of about 1 meter by 2100. "In the United States, almost 30 percent of the population lives in coastal areas, where sea level rise plays a role in flooding, shoreline erosion, and hazards from storms. Globally, 8 of the world’s 10 largest cities are near a coast, according to the U.N. Atlas of the Oceans" ([climate.gov](https://www.climate.gov/news-features/understanding-climate/climate-change-global-sea-level)).

We will use the graph you created in Part 1 to calculate effects of rising sea levels, at various [IPCC estimates](https://www.ipcc.ch/report/ar6/syr) and determine the amount of coastal land lost at each estimate. To accomplish this, the template repository includes a 2D grid of elevation values for the area surrounding Tillamook, a city along the Oregon coast at risk of displacement. `tillamook_map.png` contains an elevation map of the area we will analyze. This is a GeoTIFF representation in which brighter pixels correspond to higher elevation. Pixels at or below sea level are black.

![Elevation map of Tillamook Oregon](tillamook_map.png)

The actual elevation values have been extracted into `tillamook_elevation_map.csv`, which contains a grid of elevation values in meters above sea level for each 3-meter x 3-meter area of the map, starting in the top-left corner. 

### Implement `show_sea_levels()`

In the homework repository, review `tillamook_elevation_map.csv` and `sea_level_estimates.csv` to ensure you understand the data format.

- `tillamook_elevation_map.csv` contains a 2D grid of elevation values (in meters above sea level)
- `sea_level_estimates.csv` contains a list of low and high sea level estimates at various years in the future.

Implement `show_sea_levels()` to display: 

1. The current area of the ocean on the map, in units of $m^2$ or $km^2$
2. For each sea level estimate in `sea_level_estimates.csv`, the amount of land that would be flooded at that sea level, in the same units as #1.

#### Creating the map

Convert the 2D elevation grid in `tillamook_elevation_map.csv` into a graph, where each node has an elevation value and neighbors to its adjacent nodes. To help with this, there is a `Coordinate` class provided for you (but you don't have to use it). 

- Two nodes are adjacent if they share an edge (up, down, left, right). Do not connect diagonal nodes.
- Nodes on the border of the grid will have fewer than four neighbors.


#### Calculating ocean area

Start from a known ocean location and perform a breadth-first search (BFS) to all surrounding nodes. If a neighboring node's elevation is at or below sea level, include that neighbor in the traversal. To calculate the area of the ocean, multiply the number of nodes visited by the area of each node ($9m^2$).


### Example output

```
$ python map.py
Present ocean area: 467,946m^2
(2050, low)  sea level 0.15m floods 7,218m^2
(2050, high) sea level 0.29m floods 10,566m^2
(2100, low)  sea level 0.28m floods 10,215m^2
(2100, high) sea level 1.01m floods 2,244,753m^2
(2150, low)  sea level 0.37m floods 12,906m^2
(2150, high) sea level 1.88m floods 2,545,335m^2
```


## Part 3: Feature labeling

One common use for graphs is in component analysis. We will identify components on a map of the Deschutes National Forest and label each feature. A "feature" is an item of interest such as a lake, a road, forest, or other element. Maps tend to label features, but since they can have irregular shapes we need a heuristic to know where to place the label. We will calculate a location for each label by using the [bounding rectangle](https://en.wikipedia.org/wiki/Minimum_bounding_rectangle) methodology to put the label in the exact center of the rectangle.

### Implement `show_features()`

In the homework repository, review `deschutes_classification_map.csv` and `deschutes_labels.csv` to ensure you understand the data format. This map is still a 2D grid, but the values of each cell mean something different than the values in the elevation grid from Part 2.

- `deschutes_classification_map.csv` contains a 2D grid of [land-cover classification values](https://water.usgs.gov/nawqa/pnsp/pubs/circ1131/table1.html) at 75-meter resolution. 
- `deschutes_labels.csv` contains a list of feature names, its coordinate on the map, and the land-cover type for that coordinate. For example, most of the forest is labeled as type `42`, or "Evergreen forest land". Lakes are labeled as `52`, and Highway 97 is labeled as `14`. 

![Map of Deschutes National Forest](deschutes_map.png)

Implement `show_features()` to list all feature names in `deschutes_labels.csv`, along with the corresponding centerpoint of that feature. To calculate the centerpoint of a feature:

1. Perform BFS from the given origin coordinate to all adjacent nodes with the same land-cover type. For example, a lake is identified by land-cover type `52`, so any adjacent node that also has a type of `52` would be part of the same lake.
2. From the visited nodes, identify the nodes that are furthest north, south, east, and west. These form the minimum and maximum bounds of the feature.
3. Calculate a minimum bounding rectangle from the bounds, then find the centerpoint of that rectangle.
4. Print the feature name and its centerpoint as (row, column) coordinates on the map. 

### Example output

```
$ python map.py 
Crane Prairie Reservoir: (183,514)
Crescent Creek: (901,489)
Crescent Lake: (929,161)
Cultus Lake: (63,395)
Davis Lake: (604,417)
Deschutes National Forest: (480,390)
Deschutes River: (407,739)
Highway 97: (908,725)
Odell Lake: (711,143)
Waldo Lake: (343,87)
Wickiup Reservoir: (445,603)
```


## Part 4: Deschutes drainage basin

The [Deschutes drainage basin](https://www.deschutesriver.org/raise-the-deschutes) is the land area surrounding the Deschutes river watershed, its lakes, streams, and tributaries. The area covered by `deschutes_classification_map.csv` is a small part of the drainage basin and contains two of its largest water reservoirs, the Wickiup Reservoir and Crane Prairie Reservoir. You will map the drainage network of this area and identify which features are connected to each other via surface water. Surface water in the [land-cover classification system](https://water.usgs.gov/nawqa/pnsp/pubs/circ1131/table1.html) is any of the following:

| Type | Description |
| --- | --- |
| 51 | Streams and canals. |
| 52 | Lakes. |
| 53 | Reservoirs. |
| 54 | Bays and estuaries. |

### Implement `show_connected_components()`

A [connected component](https://en.wikipedia.org/wiki/Component_(graph_theory)) in a graph is a set of nodes that have a path between those nodes, but not to other nodes. Graphs can often contain many distinct components, and finding connected components in a graph is often implemented using Depth-First Search (DFS). We will use DFS to find all the connected water features in the Deschutes National Forest map.

To find connected components, perform DFS from each feature that does not already belong to a component. For each labeled feature in `deschutes_labels.csv`, use DFS to find all other features which are reachable by water. In other words, there is a path between them that contains only nodes with a water classification value (`51`, `52`, `53`, or `54`). Any non-water features (such as Highway 97 or Deschutes National Forest) will be a component containing only itself. 

Use `deschutes_classification_map.csv` and `deschutes_labels.csv` as the source data. 


### Example output

```
$ python map.py 
1. Crescent Creek, Crescent Lake
2. Waldo Lake
3. Deschutes National Forest
4. Wickiup Reservoir, Crane Prairie Reservoir, Cultus Lake, Deschutes River
5. Highway 97
6. Odell Lake, Davis Lake
```


## Acknowledgements

Sea level rise estimates are from the [Intergovernmental Panel on Climate Change AR6 Synthesis Report](https://www.ipcc.ch/report/ar6/syr), elevation data from [NOAA](https://coast.noaa.gov/slr/#/layer/slr/1/-13789779.923573839/5695525.252307266/13.433/satellite/none/0.8/2050/interHigh/noAccretion/NOS_Minor). Land classification values come from [USGS](https://water.usgs.gov/nawqa/pnsp/pubs/circ1131/table1.html). Deschutes drainage basin information is from the [Deschutes River Conservancy](https://www.deschutesriver.org/raise-the-deschutes).
