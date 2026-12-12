# DSCI-522-Predicting-Global-Flood-Impact-and-Damage

## Authors:

- Niroshan Benjamin
- Fang Fang
- Abdullah Naeem
- Everett Rendon

## Project Summary:

Can we predict whether a flood event causes at least one fatality using its location, timing, and reported impact characteristics? We compared multiple classification models on 129,721 historical global flood events and selected a tuned decision tree classifier that outperformed both logistic regression and a majority-class baseline, identifying roughly 73% of fatal floods on the unseen test set. These results show that flood location, year, and impact counts provide strong predictive signal for early fatality risk screening, though potential cross-source duplicates and reliance on post-event impact totals remain key limitations. Full model evaluation metrics are available in our rendered analysis report.

## How to run the analysis:

Clone the repository and enter the project directory:

``` bash
git clone https://github.com/UBC-MDS-2026-27/DSCI-522-Predicting-Global-Flood-Impact-and-Damage.git
cd DSCI-522-Predicting-Global-Flood-Impact-and-Damage
```

Create an SSH key if you do not already have one (press Enter at each prompt; without it, Docker creates a folder at `~/.ssh/id_ed25519.pub` and SSH into the container fails until you delete that folder and create the key):

``` bash
ssh-keygen -t ed25519
```

Open Docker Desktop, or start it with:

``` bash
docker desktop start
```

With Docker Desktop running, download the project image:

``` bash
docker compose pull
```

### Run the Entire Analysis
From the root directory of the repository, run:
```bash
docker compose run --rm analysis-env make all
```
This command will run the complete workflow, including data downloading, cleaning, exploratory data analysis, model training, evaluation, and building the project website (with HTML and PDF versions of the report) into `docs/`.

Because `--rm` is used, the container stops and removes itself automatically when the command finishes or fails.

### Clean the Analysis
To remove generated analysis files, run:
```bash
docker compose run --rm analysis-env make clean
```

If you want to start again from scratch and run the entire analysis again, run `Clean the Analysis` first, then run `Run the Entire Analysis` above.

### Run the Tests
To run all unit tests, run:
```bash
docker compose run --rm analysis-env uv run python -m pytest
```

### View the Rendered Report

Open `docs/index.html` to view the project website, or open `docs/analysis/flood_fatality_prediction_report.html` (or `.pdf`) to read the rendered report. Or run the following command from the project root directory:

- macOS:

``` bash
open docs/analysis/flood_fatality_prediction_report.html
```

- Windows (PowerShell):

``` powershell
start docs/analysis/flood_fatality_prediction_report.html
```

For instructions on editing the code, adding packages, or contributing to this project, see [CONTRIBUTING.md](https://github.com/UBC-MDS-2026-27/DSCI-522-Predicting-Global-Flood-Impact-and-Damage/blob/main/CONTRIBUTING.md).

## Dependencies:

- Docker Desktop (the container defined by [Dockerfile](https://github.com/UBC-MDS-2026-27/DSCI-522-Predicting-Global-Flood-Impact-and-Damage/blob/main/Dockerfile) and [docker-compose.yml](https://github.com/UBC-MDS-2026-27/DSCI-522-Predicting-Global-Flood-Impact-and-Damage/blob/main/docker-compose.yml) includes Python, `uv`, Quarto, and all required packages)
- Git

Python packages needed are listed in [pyproject.toml](https://github.com/UBC-MDS-2026-27/DSCI-522-Predicting-Global-Flood-Impact-and-Damage/blob/main/pyproject.toml). The environment is locked in [uv.lock](https://github.com/UBC-MDS-2026-27/DSCI-522-Predicting-Global-Flood-Impact-and-Damage/blob/main/uv.lock).

## Licenses:

The software code contained within this repository is licensed under the MIT license. The report is licensed under the CC BY-NC-ND 4.0. See [LICENSE.md](https://github.com/UBC-MDS-2026-27/DSCI-522-Predicting-Global-Flood-Impact-and-Damage/blob/main/LICENSE.md) for the licenses covering the project code and report.

## AI use statement:

Fang Fang: I used ChatGPT to teach me how I can insert a link to other file in the repository. Example prompts: "how I can insert a link to other file in the repository?"

Everett Rendon: The LLM I utilized to assist with my portion of the report was ChatGPT. I utilized it to generate some of the trivial plotting code in the Discussion section of the report and for some instructions on managing uv, such as a bugfix with pyproject.toml in which a folder was being generated under the assumption our project was to contain exportable functions, which it did not. It also acted as a spellcheck and proofreader after I had completed the methods, analysis, and discussion sections where it caught some small typos and old information that needed updating as our report structure changed.

Example prompts: `What code can be utilized to display the confusion matrix cleanly?` `Given this traceback, how do I resolve this uv error?` `How can I display the count of rows containing NA's?`

Niroshan Benjamin: I used Google Antigravity (Gemini and Claude models) to refine the investigative question, draft and review my preprocessing, cross-validation, and hyperparameter tuning code in modelling.ipynb, check for data leakage, draft concise GitHub issue and pull request descriptions, and troubleshoot Git/GitHub workflow steps. No custom instruction or system prompt files were used.

Example prompts:

- Check my modelling file to see if the train/test split, preprocessing pipeline, and cross-validation are correct and follow the milestone requirements

- What do I need to change in my notebook to switch from the DesInventar sheet to the Aggregated sheet?

Abdullah Naeem: In this project, I used Kiro and Google Antigravity (Claude and Gemini) to proofread and refine my portion of the exploratory data analysis and visualizations. I used them to get ideas on what visualizations might help with understanding the data based on the EDA process. I also used them to help with proofreading my writing for my section of the report. No custom instructions or system files were used from my end.

Example Prompts:

- "Check over my data visualizations and EDA to see if the chosen visualizations are relevant to the investigative question and that they follow the milestone criteria."

- "Can you proofread my writing for my section of the report and check for typos, grammatical errors, and clarity?"

## Link to the project website and rendered report:

- [View the project website on GitHub Pages](https://ubc-mds-2026-27.github.io/DSCI-522-Predicting-Global-Flood-Impact-and-Damage/)
- [View the rendered report (HTML)](https://ubc-mds-2026-27.github.io/DSCI-522-Predicting-Global-Flood-Impact-and-Damage/analysis/flood_fatality_prediction_report.html)
- [View the rendered report (PDF)](https://ubc-mds-2026-27.github.io/DSCI-522-Predicting-Global-Flood-Impact-and-Damage/analysis/flood_fatality_prediction_report.pdf)