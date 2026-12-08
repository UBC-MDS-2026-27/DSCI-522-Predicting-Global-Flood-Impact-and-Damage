.PHONY: all clean publish

all: publish

clean:
	rm -f data/processed/flood_data_cleaned.csv
	rm -f data/processed/flood_test.csv
	rm -f data/processed/flood_train.csv
	rm -f data/raw/Aggregated_Flood_Data.xlsx
	rm -rf results/*
	rm -rf analysis/flood_fatality_prediction_report.html

publish: analysis/flood_fatality_prediction_report.html
	cp -f analysis/flood_fatality_prediction_report.html docs/index.html

DATA_OUT_DIR = data/processed
RESULTS_DIR = results

DATA_URL = "https://www.sciencebase.gov/catalog/file/get/69e7e00db66b0164d0f7302d?f=__disk__c3%2F44%2Fd6%2Fc344d62cc5d115d408726fb52d9d459c6e1b5ed1"

RAW_DATA = data/raw/Aggregated_Flood_Data.xlsx

EDA_RESULTS = $(RESULTS_DIR)/eda_fatality_rate_over_time.png \
$(RESULTS_DIR)/eda_impact_by_outcome.png \
$(RESULTS_DIR)/eda_numeric_summary.csv \
$(RESULTS_DIR)/eda_top10_countries.png

REPORT_RESULTS = $(RESULTS_DIR)/best_params.csv \
$(RESULTS_DIR)/confusion_matrix.csv \
$(RESULTS_DIR)/confusion_matrix.png \
$(RESULTS_DIR)/cv_results.csv \
$(RESULTS_DIR)/test_scores.csv

TRAIN_DATA = $(DATA_OUT_DIR)/flood_train.csv
TEST_DATA = $(DATA_OUT_DIR)/flood_test.csv
SPLIT_DATA = TRAIN_DATA TEST_DATA

$(RAW_DATA): scripts/01_download_data.py
	uv run python scripts/01_download_data.py \
	--url $(DATA_URL) \
	--write-to $(RAW_DATA)

$(SPLIT_DATA) &: $(RAW_DATA) scripts/02_clean_and_split.py
	uv run python scripts/02_clean_and_split.py \
	--raw-data $(RAW_DATA) \
	--out-dir $(DATA_OUT_DIR)

$(EDA_RESULTS) &: $(SPLIT_DATA) scripts/03_eda.py
	uv run python scripts/03_eda.py \
    --train-data $(TRAIN_DATA) \
	--results-dir $(RESULTS_DIR)

$(REPORT_RESULTS) &: $(SPLIT_DATA) scripts/04_model_and_evaluate.py
	uv run python scripts/04_model_and_evaluate.py \
    --train-data $(TRAIN_DATA) \
    --test-data $(TEST_DATA) \
    --results-dir $(RESULTS_DIR)

analysis/flood_fatality_prediction_report.html: analysis/flood_fatality_prediction_report.qmd \
$(REPORT_RESULTS) \
$(EDA_RESULTS)
	uv run quarto render analysis/flood_fatality_prediction_report.qmd