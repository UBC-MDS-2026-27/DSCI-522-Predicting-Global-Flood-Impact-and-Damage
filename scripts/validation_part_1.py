import pandas as pd
import pandera.pandas as pa
from pandera.errors import SchemaErrors

# This code adresses the first 6 points on the data validation checklist. Comments within
# will point towards what box on the list they address, in the form of #X. ...

def validation_check_1(filepath='../data/raw/Aggregated_Flood_Data.xlsx'):
    """Verifies that downloaded data is read correctly.

        Function to verify the content and structure of the columns
        we'll be using to create our model. To be run immediatly
        after (or within the same) script that downloads the data.

        Tests that the data is an .xlsx file and can be read correctly,
        that important columns are not too empty, year, lat, and long
        values are in valid ranges, and that there are no duplicate
        or empty rows. 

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
        df = pd.read_excel(filepath)
    except Exception as e:
        print(f"Error reading data: {e}")
        raise

    #4: For our full data set, our target columns has missing values in ~1.21% of inputs. Using
    # this as a guideline , we round up to an acceptable missingness of 2% for the rest of the columns.
    missingness_threshhold = 0.02

    schema_1_6 = pa.DataFrameSchema({ #2: all col names used in processing are checked here,
                                         # and checking their data type's are right is #5.
        "ID":pa.Column(int), #ID is not used in our processing but we need it to verify uniqueness

        "Year":pa.Column(int,
                pa.Check.between(1800, 2026), 
                nullable=False
                ),

        "Lat":pa.Column(float, checks=[
            pa.Check.between(-90, 90),
            pa.Check(
                lambda s: s.isna().mean()<=missingness_threshhold,
                ignore_na=False)
                ],
                nullable=True
                ),

        "Lon":pa.Column(float, checks=[
            pa.Check.between(-180, 180), 
            pa.Check(
                lambda s: s.isna().mean()<=missingness_threshhold,
                ignore_na=False)
                ],
                nullable=True
                ),

        "Country":pa.Column(str, nullable=False),
        
        "Affected":pa.Column(float, checks=[pa.Check(
                lambda s: s.isna().mean()<=missingness_threshhold,
                ignore_na=False),
                pa.Check.ge(0)
                ],
                nullable=True
                ),
        
        "Fatalities": pa.Column(float, checks=[
            pa.Check(
                lambda s: s.isna().mean()<=missingness_threshhold,
                ignore_na=False),
                pa.Check.ge(0)
                ],
                nullable=True
                )

    }, unique=['ID'], report_duplicates="exclude_first",
       checks=pa.Check(lambda df: ~df[
        ['Year','Lat','Lon','Country','Affected','Fatalities']
       ].isna().all(axis=1), #3: empty rows are checked for here
       ignore_na=False, error="Empty rows found."))  #6: Duplicate rows are checked for here

    
    try:
        validated_df = schema_1_6.validate(df, lazy=True)
        print("Dataset passed all checks!")
        return validated_df
    except SchemaErrors as err:
        print("Dataset failed validation:")
        print(err.failure_cases)
        raise