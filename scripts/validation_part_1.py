import pandas as pd
import pandera.pandas as pa
from pandera.errors import SchemaErrors

# This code adresses the first 6 points on the data validation checklist. Comments within
# will point towards what box on the list they address, in the form of #X. ...

#4: For our full data set, our target columns has missing values in ~1.21% of inputs. In our feature
    # columns, 'affected' has the most missingness of ~2.17% - given the size of our dataset, we still
    # consider this to be a valuable feature, and given that 'acceptable missingness' is pretty arbitrary,
    # we can use these two as guidelines to set a 3% acceptable missingness for the rest of the columns.
def missingnesscheck(threshold=0.03):
    """Checks missingness of a column vs. a given threshold.
    Args: threshold: missingness threshold, default 3%. 
    Returns: Error if missingness threshold is exceeded.
    """
    return pa.Check(lambda s: s.isna().mean()<=threshold,
        ignore_na=False, 
        error=f"Missingness needs to be <={threshold}")


def import_validation_check(filepath='../data/raw/Aggregated_Flood_Data.xlsx', target_sheet='Aggregated'):
    """Verifies that downloaded data is read correctly.

        Function to verify the content and structure of the columns
        we'll be using to create our model. To be run immediatly
        after (or within the same) script that downloads the data.

        Tests that the data is an .xlsx file that can be read correctly,
        that important columns are not too empty, and that there are 
        no duplicate or empty rows.

        More stringent requirements on the form and cleanlieness of 
        data will be imposed after processing. 

    Args:
        filepath: path to the raw data to be checked. 
            Default path is where the data is
            downloaded by default.

    Returns:
        pd.DataFrame: The validated DataFrame if all checks pass.

    Raises:
        ValueError: if filepath is not a string or doesn't point to an .xlsx file.
        SchemaErrors: if the data fails Pandera validation.

    """    
    if not isinstance(filepath, str):
        raise ValueError("Filepath expected a string")
    if not filepath.endswith(".xlsx"): #1: checking data file format here
        raise ValueError("Filepath expected an .xlsx file")

    try:
        df = pd.read_excel(filepath, sheet_name=target_sheet)
    except Exception as e:
        print(f"Error reading data: {e}")
        raise

    schema_1_6 = pa.DataFrameSchema({ #2: all col names used in processing are checked here,
                                      # These checks are revisted for the cleaned data function 
                                      # after this one.

        "ID":pa.Column(int), #ID is not used in our processing but we need it to verify uniqueness

        "Year":pa.Column(checks=missingnesscheck(), nullable=True),

        "Lat":pa.Column(checks=missingnesscheck(), nullable=True),

        "Lon":pa.Column(checks=missingnesscheck(), nullable=True),

        "Country":pa.Column(checks=missingnesscheck(), nullable=True),
        
        "Affected":pa.Column(checks=missingnesscheck(), nullable=True),

        "Injured":pa.Column(checks=missingnesscheck(), nullable=True),
        
        "Fatalities": pa.Column(checks=missingnesscheck(), nullable=True)

    }, unique=['ID'], report_duplicates="exclude_first", #6: Duplicate rows are checked for here
       checks=pa.Check(lambda df: ~df[
        ['Year','Lat','Lon','Country','Affected','Injured','Fatalities']
       ].isna().all(axis=1), #3: empty rows are checked for here
       ignore_na=False, error="Empty rows found."))
    
    try:
        validated_df = schema_1_6.validate(df, lazy=True)
        print("Downloaded data passed all checks!")
        return validated_df
    except SchemaErrors as err:
        print("Downloaded data failed validation:")
        print(err.failure_cases)
        raise
    



def cleaned_validation_check_1(df):
    """Verifies that cleaned data is correctly formatted and usable.

        Function to verify the content and structure of the columns
        we'll be using to create our model, post-cleaning. To be run 
        AFTER (or within the same) script that cleans the data.

        Identical checks as import_validation_check, but verifies that
        dates, longitudes, latitudes, affected and fatalities are
        not invalid numbers.

    Args:
        df: post cleaning dataframe whose content needs to be
        validated.

    Returns:
        pd.DataFrame: The validated DataFrame if all checks pass.

    Raises:
        ValueError: if df is not a Pandas dataframe.
        SchemaErrors: if the data fails Pandera validation.

    """

    if not isinstance(df, pd.DataFrame):
        raise ValueError("Expected df to be a Pandas dataframe")

    schema_1_6 = pa.DataFrameSchema({ #5: Correct data types are checked for 
                                      # in these lines, as they weren't in
                                      # the first function.

        "Year":pa.Column(int, checks=[
            missingnesscheck(),
            pa.Check.between(1000, 2027),
            ],
            nullable=True
            ),

        "Lat":pa.Column(float, checks=[
            missingnesscheck(),
            pa.Check.between(-90, 90),
            ],
            nullable=True
            ),

        "Lon":pa.Column(float, checks=[
            missingnesscheck(),
            pa.Check.between(-180, 180), 
            ],
            nullable=True
            ),

        "Country":pa.Column(str, checks=[
            missingnesscheck()
            ],
            nullable=True),
        
        "Affected":pa.Column(float, checks=[
            missingnesscheck(),
            pa.Check.ge(0)
            ],
            nullable=True
            ),
        
        "Injured":pa.Column(float, checks=[
            missingnesscheck(),
            pa.Check.ge(0)
            ],
            nullable=True
            ),

        "Fatalities": pa.Column(float, checks=[
            missingnesscheck(),
            pa.Check.ge(0)
            ],
            nullable=True
            )

    },
       checks=pa.Check(lambda df: ~df[
        ['Year','Lat','Lon','Country','Affected','Injured','Fatalities']
       ].isna().all(axis=1),
       ignore_na=False, error="Empty rows found."))

    try:
        validated_df = schema_1_6.validate(df, lazy=True)
        print("Cleaned dataset passed all checks!")
        return validated_df
    except SchemaErrors as err:
        print("Cleaned dataset failed validation:")
        print(err.failure_cases)
        raise