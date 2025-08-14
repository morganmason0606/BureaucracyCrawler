# Bureaucracy Crawler
This program is designed to process policy documents to neatly order and guide multi-step processes through the analysis of available documents

this project was done with conda and npm
- graph_editor contains a package.json file
- the top level as a conda environment.yml

at top level, there are several notebooks and python files to explore using llms to analyze processes
- add a `.env` file with an open api key
- make sure you have the conda environment set up

in graph_editor, there is a node electron project with a graph based editor and a flask backend
- install the packages in package.json
- setup the conda environment from the top level
- in the graph_editor/backend folder, add a `.env` file with a gemini api key
- run `npm run start` to start both concurrently

