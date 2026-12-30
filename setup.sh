#!/bin/bash
# Unpacks the downloaded files. Run it from the main TransLIST folder.
# It skips a zip that is not there, and you can run it again after adding one.

unpack() {   # zip file, folder, [only these files]
    if [ -f "$1" ]; then
        echo "Unpacking $1"
        mkdir -p "$2"
        unzip -q -o "$1" ${3:+"$3"} -d "$2"
    else
        echo "Not found, skipped: $1"
    fi
}

unpack sktWS.zip .
unpack saved_models.zip V0/saved_models
unpack SIGHUM_SHR_Lattices.zip .
unpack SIGHUM_Ngram_Lattices.zip .
unpack Hack_Lattices.zip .
unpack skt.zip skt 'After_graphml/*'   # the sentence graphs, from Zenodo

# Older archives, if you have them
for z in SIGHUM_GraphMLs.zip SIGHUM_embeds.zip; do [ -f "$z" ] && unpack "$z" .; done
[ -f Hackathon_data.zip ] && unpack Hackathon_data.zip Hackathon_data

mkdir -p V0/log V0/logs V0/cache
echo "Done. Next: make the embeddings (see step 2 of the README)."
