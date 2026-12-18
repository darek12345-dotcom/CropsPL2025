# Data sources and attribution

This package contains aggregate research findings and fitted summaries. It omits original parcel geometries, images and individual embeddings. Source terms remain separate from the dataset licence for the author's code and summaries.

## Crop declarations

Agencja Restrukturyzacji i Modernizacji Rolnictwa (ARiMR), Poland. [Geoportal](https://www.gov.pl/web/arimr/geoportal-arimr---serwis-z-danymi-przestrzennymi), crop declarations for the 2025 campaign, layer gsaa_wfs:uprawy_2025. Approximate acquisition date reported by the author: 15 March 2026. The campaign year does not establish the production timestamp. The exact production date remains unverified. The WFS address appears in the dataset file v31/README.md.

Processing included geometry checks, sampling, spatial partitions, guard exclusion, extraction of satellite features, model fitting and aggregation. The author is responsible for these analyses. See [ARiMR reuse conditions](https://www.gov.pl/web/arimr/ponowne-wykorzystywanie-informacji-sektora-publicznego). The source layer is not redistributed. Consult the provider for layer-specific conditions.

## Satellite products

The AlphaEarth Foundations Satellite Embedding dataset is produced by Google and Google DeepMind.

[Satellite Embedding V1, annual, 2025](https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_SATELLITE_EMBEDDING_V1_ANNUAL), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Parcel-level feature extraction and aggregation were performed by the author. Brown et al. (2025), https://doi.org/10.48550/arXiv.2507.22291.

Contains modified Copernicus Sentinel data 2025.

[Sentinel-2 surface reflectance, harmonized Level-2A](https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_S2_SR_HARMONIZED). Processing included masking, spectral indices and monthly feature aggregation. [Sentinel legal notice](https://sentinels.copernicus.eu/documents/247904/690755/Sentinel_Data_Legal_Notice).

Google [Cloud Score+ S2 Harmonized V1](https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_CLOUD_SCORE_PLUS_V1_S2_HARMONIZED), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Used to filter satellite observations by quality. Pasquarella et al. (2023), https://doi.org/10.1109/CVPRW59228.2023.00206.

## Published summaries and source material

The 2025 campaign identifies the observation period. The acquisition date is an author estimate. No original WFS export, satellite raster, parcel-level embedding or individual prediction is distributed. The results describe agreement with declarations in the sampled test set. Satellite-based model predictions are analytical outputs. The national outline used in the maps comes from Natural Earth via QGIS (see the regional README in the dataset).

## Licence scope

CC BY 4.0 applies to the original research summaries, figures, and documentation to the extent that the depositor holds the relevant rights. The accompanying code (Python scripts, the notebook and the requirements files) is additionally licensed under the MIT licence; see the dataset LICENSE. Cite Dariusz Gozdowski and the dataset DOI 10.17632/gzjdwmkk94.1, link to https://creativecommons.org/licenses/by/4.0/ and identify changes. No rights in the underlying source databases, imagery, external software or third-party marks are granted by this deposit.
