

import pandas as pd

evidence = pd.read_csv("s3://climl-us-bucket/Optum_Health_Data_Assets/V3/v3_00_DE/assets/dedup/eval/suki975_CM_Local_and_SukiCodes_in_text.csv")

import ast
from ast import literal_eval

evidence["Suki_Codes"] = evidence["Suki_Codes"].apply(literal_eval)
evidence["Suki_Descriptions"] = evidence["Suki_Descriptions"].apply(literal_eval)
evidence["Perf_CM_outputs_with_suki_codes_in_text"] = evidence["Perf_CM_outputs_with_suki_codes_in_text"].apply(literal_eval)
evidence["Perf_CM_desc_with_suki_codes_in_text"] = evidence["Perf_CM_desc_with_suki_codes_in_text"].apply(literal_eval)
evidence["Local_run_CM"] = evidence["Local_run_CM"].apply(literal_eval)


import sys
import os

# Add the local project directory to Python path
local_project_path = "/home/sagemaker-user/user-default-efs/klevacher/GIT/code_matching/optum-enlp-code-description-matcher"
if local_project_path not in sys.path:
    sys.path.insert(0, local_project_path)

# Verify the path is correct
print(f"Added to sys.path: {local_project_path}")
print(f"medmatch directory exists: {os.path.exists(os.path.join(local_project_path, 'medmatch'))}")
print(f"matcher.py exists: {os.path.exists(os.path.join(local_project_path, 'medmatch', 'matcher.py'))}")

import importlib

# Reload the medmatch module to use local code
if 'medmatch' in sys.modules:
    importlib.reload(sys.modules['medmatch'])
    importlib.reload(sys.modules['medmatch.matcher'])

# Now import as usual - it will use your local code
from medmatch import Matcher, Config

from medmatch import Matcher, Config

# customer_formatted = [
#   {"refid":"customer_1","code":"I50.22","content":"Acute on chronic systolic heart failure"},
#   {"refid":"customer_2","code":"I10","content":"Hypertension"},
#   {"refid":"customer_3","content":"Heart failure, unspecified"},
#   {"refid":"customer_4","code":"","content":"CKD, Stage 3b"},
#   {"refid":"customer_5","code":"Z00.00","content":"Encounter without abnormal findings"},
# ]

# optum_formatted = [
#   {"code":"I50.22","content":"Acute on chronic systolic heart failure"},
#   {"code":"I11.0","content":"Hypertensive heart disease with heart failure"},
#   {"code":"N18.32","content":"Chronic Kidney Disease, Stage 3b"},
#   {"code":"Z00.01","content":"Encounter with abnormal findings"},
# ]

customer_formatted = [
  {"refid":"customer_1","code":"I50.22","description":"Acute on chronic systolic heart failure"},
  {"refid":"customer_2","code":"I10","description":"Hypertension"},
  {"refid":"customer_3","description":"Heart failure, unspecified"},
  {"refid":"customer_4","code":"","description":"CKD, Stage 3b"},
  {"refid":"customer_5","code":"Z00.00","description":"Encounter without abnormal findings"},
]

optum_formatted = [
  {"code":"I50.22","description":"Acute on chronic systolic heart failure"},
  {"code":"I11.0","description":"Hypertensive heart disease with heart failure"},
  {"code":"N18.32","description":"Chronic Kidney Disease, Stage 3b"},
  {"code":"Z00.01","description":"Encounter with abnormal findings"},
]


cfg = Config(
    prefer='optum',   # keep Optum wording for matched pairs
    min_score=0.6,    # fuzzy acceptance threshold
    abbrev_map=None   # None => use default expansions (ckd/htn/hf)
)

matcher = Matcher(cfg)
customer_normalised_desc, optum_normalised_desc, union_normalised_desc, matches = matcher.match(customer_formatted, optum_formatted)

display(matches)




def create_matcher_input(row, code_col, desc_col, doc_id_col):
    """
    Process a single evidence dataframe row to create customer_formatted entries.
    
    Args:
        row: Pandas Series with doc_id, code, and description columns
        code_col: Name of the column containing codes (default: 'Suki_Codes')
        desc_col: Name of the column containing descriptions (default: 'Suki_Descriptions')
        doc_id_col: Name of the column containing document IDs (default: 'doc_id')
    
    Returns:
        List of dictionaries with format [{"refid": doc_id, "code": code, "content": description}, ...]
    """
    entries = []
    doc_id = row[doc_id_col]
    
    
    # suki_codes = row[code_col] if pd.notna(row[code_col]) and len(row[code_col]) > 0 else []
    # suki_descriptions = row[desc_col] if pd.notna(row[desc_col]) and len(row[desc_col]) > 0 else []
    
    # Handle cases where lists might have different lengths
    max_len = max(len(row[code_col]), len(row[desc_col]))
    
    # Create entries for each code-description pair
    for i in range(max_len):
        code = row[code_col][i] if i < len(row[code_col]) else ""
        description = row[desc_col][i] if i < len(row[desc_col]) else ""
        
        # Only add if we have at least a code or description
        if code or description:
            entry = {
                "refid": f"{doc_id}" if max_len > 1 else doc_id,  # Add index if multiple entries per doc
                "code": code,
                "description": description
            }
            entries.append(entry)
    
    return entries


evidence.loc[evidence['Perf_CM_outputs_with_suki_codes_in_text'].apply(lambda x: 'Z23' in x),['Suki_Codes', 'Suki_Descriptions', 'Perf_CM_outputs_with_suki_codes_in_text']]
# TODO check indices where Z23 was unmatched if we were predicting this



evidence['customer_formatted_matcher_input'] = evidence.apply(
    lambda row: create_matcher_input(row, code_col='Suki_Codes', desc_col='Suki_Descriptions', doc_id_col='doc_id'),
    axis=1
)

evidence['optum_formatted_matcher_input'] = evidence.apply(
    lambda row: create_matcher_input(row, code_col='Perf_CM_outputs_with_suki_codes_in_text', desc_col='Perf_CM_desc_with_suki_codes_in_text', doc_id_col='doc_id'),
    axis=1
)



display(evidence[['Suki_Codes', 'Suki_Descriptions', 'customer_formatted_matcher_input']].head())
display(evidence[['Perf_CM_outputs_with_suki_codes_in_text', 'Perf_CM_desc_with_suki_codes_in_text', 'optum_formatted_matcher_input']].head())


# pd.set_option('display.max_colwidth', None)
# pd.set_option('display.max_rows', None)
# display(evidence['customer_formatted_matcher_input'].head(10))


from medmatch import Matcher, Config
from collections import Counter

cfg = Config(
    prefer='optum',   # keep Optum wording for matched pairs
    min_score=0.6,    # fuzzy acceptance threshold
    abbrev_map=None   # None => use default expansions (ckd/htn/hf)
)

matcher = Matcher(cfg)


# Apply matcher.match to each row and store results
def apply_matcher(row):
    customer_data = row['customer_formatted_matcher_input']
    optum_data = row['optum_formatted_matcher_input']
    _, _, _, matches = matcher.match(customer_data, optum_data)
    return matches


#CREATE COLUMNS FOR CODE MATCHES AND UNMATCHES
evidence['matches'] = evidence.apply(apply_matcher, axis=1)
evidence['matches_customer_codes'] = evidence['matches'].apply(lambda matches_list: [match['external_code'] for match in matches_list])
evidence['matches_optum_codes'] = evidence['matches'].apply(lambda matches_list: [match['optum_code'] for match in matches_list])


evidence['un_matched_customer_codes'] = evidence.apply( lambda row: list(set(row['Suki_Codes']) - set(row['matches_customer_codes'])),  axis=1)
evidence['un_matched_optum_codes'] = evidence.apply( lambda row: list(set(row['Perf_CM_outputs_with_suki_codes_in_text']) - set(row['matches_optum_codes'])),  axis=1)

evidence[['un_matched_customer_codes','Suki_Codes','matches_customer_codes', 'matches_optum_codes', 'un_matched_optum_codes', 'Perf_CM_outputs_with_suki_codes_in_text']].head(5)




def identify_unmatched_customer_codes(customer_formatted, matches):
  """
  Identify customer entries that were not matched.
  
  NOTE: not doing direct code matching like in Deepayan's code since we want to 
  leverage the matcher results which may include fuzzy matches on descriptions.

  Args:
    customer_formatted: List of customer entries with refid and code fields
    matches: List of match results from matcher.match()
  
  Returns:
    List of unmatched customer entries
  """
  # Add refid_code key to customer_formatted entries
  for entry in customer_formatted:
    entry['refid_code'] = f"{entry['refid']}_{entry.get('code', '')}"
    entry['code_desc'] = f"{entry.get('code', '')} | {entry.get('description', '')}"
  
  # Extract matched external_ids from matches
  matched_customer_ids_codes = {f"{match['external_id']}_{match['external_code']}" for match in matches}
  
  # Find unmatched customer entries
  unmatched_customer = [entry for entry in customer_formatted if entry['refid_code'] not in matched_customer_ids_codes]
  
  return unmatched_customer



def identify_unmatched_optum_codes(optum_formatted, matches):
  """
  Identify optum entries that were not matched.
  
  Args:
    optum_formatted: List of optum entries with code and description fields
    matches: List of match results from matcher.match()
  
  Returns:
    List of unmatched optum entries
  """
  # Extract matched optum_codes from matches
  matched_optum_codes = {match['optum_code'] for match in matches}
  
  # Find unmatched optum entries
  unmatched_optum = [entry for entry in optum_formatted if entry['code'] not in matched_optum_codes]
  
  return unmatched_optum

optum_formatted = [
  {"code":"I50.22","description":"Acute on chronic systolic heart failure"},
  {"code":"I11.0","description":"Hypertensive heart disease with heart failure"},
  {"code":"N18.32","description":"Chronic Kidney Disease, Stage 3b"},
  {"code":"Z00.01","description":"Encounter with abnormal findings"},
]



unmatched_customer = identify_unmatched_customer_codes(customer_formatted, matches)

print("Unmatched customer entries:")
for entry in unmatched_customer:
  print(f"  refid: {entry['refid']}, code: {entry.get('code', '')}, description: {entry.get('description', '')}")

unmatched_optum = identify_unmatched_optum_codes(optum_formatted, matches)

print("\nUnmatched optum entries:")
for entry in unmatched_optum:
  print(f"  code: {entry['code']}, description: {entry['description']}")

def identify_unmatched_customer_codes(customer_codes, matches):
  """
  Identify customer entries that were not matched.
  
  NOTE: not doing direct code matching like in Deepayan's code since we want to 
  leverage the matcher results which may include fuzzy matches on descriptions.

  Args:
    customer_formatted: List of customer entries with refid and code fields
    matches: List of match results from matcher.match()
        format is:
            [{'type': 'exact',
            'external_id': 'customer_4',
            'external_code': '',
            'optum_code': 'N18.32',
            'external_description': 'CKD, Stage 3b',
            'optum_description': 'Chronic Kidney Disease, Stage 3b',
            'scores': {'code': 0.0,
            'tf': 1.0,
            'jaccard': 1.0,
            'semantic': 0.0,
            'composite': 0.55}}]
  
  Returns:
    List of unmatched customer entries
  """
  # Add refid_code key to customer_formatted entries
  for entry in customer_formatted:
    entry['refid_code'] = f"{entry['refid']}_{entry.get('code', '')}"
    entry['code_desc'] = f"{entry.get('code', '')} | {entry.get('description', '')}"
  
  # Extract matched external_ids from matches
  matched_customer_ids_codes = {f"{match['external_id']}_{match['external_code']}" for match in matches}
  
  # Find unmatched customer entries
  unmatched_customer = [entry for entry in customer_formatted if entry['refid_code'] not in matched_customer_ids_codes]
  
  return unmatched_customer


# unmatched codes in suki AND optum
evidence['new_customer_codes_unmatched_in_optum_codes'] = evidence.apply(lambda row: identify_unmatched_customer_codes(row['customer_formatted_matcher_input'], row['matches']), axis=1)
evidence['new_customer_codes_unmatched_in_optum_codes'].head(5)








# unmatched codes in suki AND optum
evidence['customer_codes_unmatched_in_optum_codes'] = evidence.apply(lambda row: identify_unmatched_customer_codes(row['customer_formatted_matcher_input'], row['matches']), axis=1)
# Flatten and count unique codes from customer_codes_unmatched_in_optum_codes
evidence['total_customer_codes_unmatched_in_optum_codes'] = evidence['customer_codes_unmatched_in_optum_codes'].apply(len)

evidence['optum_codes_unmatched_in_customer_codes'] = evidence.apply(lambda row: identify_unmatched_optum_codes(row['optum_formatted_matcher_input'], row['matches']), axis=1)
evidence['total_optum_codes_unmatched_in_customer_codes'] = evidence['optum_codes_unmatched_in_customer_codes'].apply(len)

#CREATE ROW METRICS COLUMNS
evidence['total_matches'] = evidence['matches'].apply(len)
evidence['total_suki_codes'] = evidence['Suki_Codes'].apply(len)
evidence['total_optum_cm_codes'] = evidence['Perf_CM_outputs_with_suki_codes_in_text'].apply(len)
evidence['percentage_match_suki_code'] = evidence['total_matches'].div(evidence['total_suki_codes']).fillna(0)
evidence['percentage_match_optum_cm_codes'] = evidence['total_matches'].div(evidence['total_optum_cm_codes']).fillna(0)





def count_unmatched_codes(unmatched_codes_series):
    """
    Count occurrences of unique codes from a series of unmatched code entries.
    
    Args:
        unmatched_codes_series: pandas Series where each element is a list of dictionaries
                               containing 'code' field
    
    Returns:
        Counter object with code counts
    """
    all_unmatched_codes = [
        entry.get('code') 
        for row in unmatched_codes_series 
        for entry in row 
        if entry.get('code')
    ]
    code_counts = Counter(all_unmatched_codes)
    return pd.DataFrame(code_counts.items(), columns=['code', 'count']).sort_values('count', ascending=False).reset_index(drop=True)


# CREATE GLOBAL METRICS
all_suki_codes = set(code for codes in evidence["Suki_Codes"] if isinstance(codes, list) for code in codes)
unique_suki_codes = sorted(all_suki_codes)


all_optum_codes = set(code for codes in evidence["Perf_CM_outputs_with_suki_codes_in_text"] if isinstance(codes, list) for code in codes)
unique_optum_codes = sorted(all_optum_codes)

unmatched_customer_code_counts = count_unmatched_codes(evidence['customer_codes_unmatched_in_optum_codes'])
unmatched_optum_code_counts = count_unmatched_codes(evidence['optum_codes_unmatched_in_customer_codes'])




df_display_evidence = evidence[['doc_id', 
                                'total_matches', 
                                'percentage_match_suki_code', 
                                'percentage_match_optum_cm_codes', 
                                'total_optum_codes_unmatched_in_customer_codes',
                                'total_customer_codes_unmatched_in_optum_codes',
                                'total_suki_codes', 
                                'total_optum_cm_codes',
                                'matches', 
                                'customer_codes_unmatched_in_optum_codes', 
                                'optum_codes_unmatched_in_customer_codes'
                                ]].head(5)

pd.set_option('display.max_colwidth', 60)  # Adjust width as needed
pd.set_option('display.width', None)
display(df_display_evidence)


def summarise_metrics(evidence, unique_suki_codes, unique_optum_codes):
    """
    Summarise key metrics from the evidence dataframe.
    
    Args:
        evidence: pandas DataFrame with relevant columns
    """
    metrics = {}
    metrics['Total customer codes unmatched in optum codes - Sum'] = evidence['total_customer_codes_unmatched_in_optum_codes'].sum()
    metrics['Total customer codes unmatched in optum codes - Mean '] = evidence['total_customer_codes_unmatched_in_optum_codes'].mean()


    metrics['Total optum codes unmatched in customer codes - Sum'] = evidence['total_optum_codes_unmatched_in_customer_codes'].sum()
    metrics['Total optum codes unmatched in customer codes - Mean'] = evidence['total_optum_codes_unmatched_in_customer_codes'].mean()
    
    metrics['Total unique customer codes'] = len(unique_suki_codes)
    metrics['Total unique Optum codes'] = len(unique_optum_codes)

    metrics['Mean customer code count'] = evidence['total_suki_codes'].mean()
    metrics['Mean Optum code count'] = evidence['total_optum_cm_codes'].mean()
    
    metrics['Mean customer codes percentage Match'] = evidence['percentage_match_suki_code'].mean()
    metrics['Mean Optum codes percentage Match'] = evidence['percentage_match_optum_cm_codes'].mean()

    
    ret = pd.DataFrame(list(metrics.items()), columns=['Metric', 'Value'])
    ret['Value'] = ret['Value'].apply(lambda x: f"{x:.2f}".rstrip('0').rstrip('.') if isinstance(x, float) else x)
    return ret
    
metrics_df = summarise_metrics(evidence, unique_suki_codes, unique_optum_codes)
# Set pandas display options for better text wrapping
pd.set_option('display.max_colwidth', 60)  # Adjust width as needed
pd.set_option('display.width', None)
display(metrics_df)

#IGNORE THESE METRICS FOR NOW
# evidence["Count_Local_CM"] = evidence["Local_run_CM"].apply(safe_len)
# avg_local = evidence["Count_Local_CM"].mean()
# evidence["Perf_Not_in_Local"] = perf_not_in_local
# evidence["Extra_Perf_Count"] = extra_perf_counts


# Extract all 'code_desc' values from customer_codes_unmatched_in_optum_codes dictionaries and count occurrences
from collections import Counter
unmatched_customer_code_desc_values = [entry.get('code_desc') for row in evidence['customer_codes_unmatched_in_optum_codes'] for entry in row if entry.get('code_desc')]
unmatched_customer_code_desc_counts = Counter(unmatched_customer_code_desc_values)

# Display in decreasing order of count
print(f"Total unique unmatched customer code_desc values: {len(unmatched_customer_code_desc_counts)}")
print(f"Total occurrences of unmatched customer code_desc: {sum(unmatched_customer_code_desc_counts.values())}")
print("\nTop unmatched customer code_desc values by frequency:")
code_desc_df = pd.DataFrame(unmatched_customer_code_desc_counts.most_common(), columns=['code_desc', 'count'])
display(code_desc_df)


import numpy as np
import pandas as pd
import ast
import pickle
import s3fs
from itertools import product
from typing import List, Union
import boto3
import py7zr  
import io
import os
import pyarrow as pa
import pyarrow.parquet as pq
from sklearn.metrics import classification_report, precision_recall_fscore_support, accuracy_score
from sklearn.preprocessing import MultiLabelBinarizer
import matplotlib.pyplot as plt
from pathlib import Path

import numpy as np  
import pandas as pd  
  
from sklearn.metrics import (  
    accuracy_score,  
    precision_score,  
    recall_score,  
    f1_score,  
    hamming_loss  
)  
from sklearn.preprocessing import MultiLabelBinarizer 


import yaml

#TODO change all prints to using LOGGING for nohup
#TODO put python types 
#TODO put in function docs

script_dir = os.path.dirname(os.path.abspath(__file__))

config_path = os.path.join(script_dir, "config.yml")

with open(config_path, "r") as file:
    config = yaml.safe_load(file)
    
    
code_type = config["hyper_params"]["code_type"]

path_output = Path(script_dir, "..", config["results"]["output_dir"], code_type)
path_output.mkdir(parents=True, exist_ok=True)

path_cache = Path(script_dir, "..", config["use_cache"]["path_cache"], code_type)
path_cache.mkdir(parents=True, exist_ok=True)


# Function to assign percentiles  
def assign_percentile(cum_pct):
    if cum_pct <= 20:  
        return 20  
    elif cum_pct <= 40:  
        return 40  
    elif cum_pct <= 60:  
        return 60  
    elif cum_pct <= 80:  
        return 80  
    else:  
        return 100  


def create_top_codes_tiers(method):

    code_counts = pd.read_csv(config[code_type]["code_counts"])

    code_counts = code_counts.sort_values("Count",ascending = False)
    #TODO set these percentile ranges (20 to 100) in config file instead
    if method == "raw_codes":
        top_100 = set(code_counts.head(100)["Code"])
        top_80 = set(code_counts.head(80)["Code"])
        top_60 = set(code_counts.head(60)["Code"])
        top_40 = set(code_counts.head(40)["Code"])
        top_20 = set(code_counts.head(20)["Code"])
    else:
        code_counts['CumulativePercentage'] = code_counts['Percentage'].cumsum()  
        # Assign percentiles  
        code_counts['Percentile'] = code_counts['CumulativePercentage'].apply(assign_percentile)  
        
        # Extract cumulative sets of Codes  
        top_20 = set(code_counts[code_counts['Percentile'] <= 20]['Code'])  
        top_40 = set(code_counts[code_counts['Percentile'] <= 40]['Code'])  
        top_60 = set(code_counts[code_counts['Percentile'] <= 60]['Code'])  
        top_80 = set(code_counts[code_counts['Percentile'] <= 80]['Code'])  
        top_100 = set(code_counts[code_counts['Percentile'] <= 100]['Code'])  
        
    tiers = {
        20:  top_20,
        40:  top_40
        # 60:  top_60,
        # 80:  top_80,
        # 100: top_100
    }

    print("Top codes:", ", ".join([f"Top {k}: {len(v)}" for k, v in sorted(tiers.items())]))

    return tiers

##formatting zip codes
def format_zip_codes(df, column_name):

    # Only process ZIP values that are not Nan
    mask = df[column_name].notna()

    # Convert PAT_ZIP to string and remove '.0' if present
    # Padding ZIP codes to 5 digits
    df.loc[mask, column_name] = (
        df.loc[mask, column_name]
        .astype(str)
        .str.replace('.0', '', regex=False)
        .str.zfill(5)
    )

def create_ehr_df(path_epic_ehr_east_west, path_epic_ehr_wa):
    df_epic_ehr_east_west = pd.read_csv(path_epic_ehr_east_west)
    print('Shape df_epic_ehr_east_west: {}'.format(df_epic_ehr_east_west.shape))

    df_epic_ehr_wa = pd.read_csv(path_epic_ehr_wa)

    if 'NPI_ZIP' not in df_epic_ehr_wa.columns:
        df_epic_ehr_wa['NPI_ZIP'] = None

    print('Shape df_epic_ehr_wa: {}'.format(df_epic_ehr_wa.shape))

    df_epic_ehr = pd.concat([df_epic_ehr_east_west, df_epic_ehr_wa], ignore_index=True)

    format_zip_codes(df_epic_ehr, 'PAT_ZIP')
    format_zip_codes(df_epic_ehr, 'NPI_ZIP')
    print('Shape df_epic_ehr: {}'.format(df_epic_ehr.shape))
    return df_epic_ehr


def create_svi_df(path_svi):
    df_zip_to_svi = pd.read_csv(path_svi)

    df_zip_to_svi = df_zip_to_svi.rename(columns={'zipcode': 'PAT_ZIP'})

    format_zip_codes(df_zip_to_svi, 'PAT_ZIP')
    return df_zip_to_svi

def evaluate_tier_codelevel(pred_df, top_codes, true_col,pred_col):
    labels = list(top_codes)
    # print("Length of labels",len(labels))
    top_set = set(labels)
 
    true_sets_all = [set(c) & top_set for c in pred_df[true_col].to_list()]
    pred_sets_all = [set(c) & top_set for c in pred_df[pred_col].to_list()]
 
    keep = [len(s) > 0 for s in true_sets_all]
 
    true_sets = [s for s,k in zip(true_sets_all,keep) if k]
    pred_sets = [s for s,k in zip(pred_sets_all,keep) if k]
 
    counts = len(true_sets)
 
    if counts == 0:
        return 0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0
 
    mlb = MultiLabelBinarizer(classes = labels)
    y_true = mlb.fit_transform(true_sets)
    y_pred = mlb.transform(pred_sets)
 
    acc = accuracy_score(y_true,y_pred)
    code_acc = accuracy_score(y_true.ravel(),y_pred.ravel())
    prec = precision_score(y_true,y_pred, average = "micro", zero_division = 0)
    rec = recall_score(y_true,y_pred, average = "micro", zero_division = 0)
    f1 = f1_score(y_true,y_pred, average = "micro", zero_division = 0)
    ham = hamming_loss(y_true,y_pred)
    # ham = hamming_loss(y_true,y_pred)
    log_ham_loss = np.log(ham + 1e-12)
 
    # base = pred_sets if avg_on == "pred" else true_sets
 
    avg_codes_truth = float(np.mean([len(s) for s in true_sets]))
    avg_codes_pred = float(np.mean([len(s) for s in pred_sets]))
 
    sum_codes_truth = float(np.sum([len(s) for s in true_sets]))
    sum_codes_pred = float(np.sum([len(s) for s in pred_sets]))
 
    return acc, code_acc, prec, rec, f1, log_ham_loss, avg_codes_truth, avg_codes_pred, counts, sum_codes_truth, sum_codes_pred, len(labels)
 

def create_fusion_prediction_parquet(parquet_file, cpt_results):
    
    print("Creating Parquet file")
    doc_ids = np.asarray(cpt_results['doc_ids'])
    pred    = np.asarray(cpt_results['predicted_case_scores'])
    codes   = cpt_results['target_case_codes']
    id2label = {idx: label for idx, label  in enumerate(cpt_results['supported_codes_list'])}

    threshold = config["hyper_params"]["threshold"]

    rows,cols = np.nonzero(pred>=threshold)

    print("Building data frame with code names")
    tmp = pd.DataFrame(
        {
            'doc_idx': rows,
            'label':[id2label[i] for i in cols]
        }
    )

    agg = (
        tmp.groupby("doc_idx")
        .agg(pred_labels = ("label",list))
        .reindex(range(pred.shape[0]),fill_value=[])

    )
    #TODO rename doc_id to the final docID etc
    pred_df = (
        pd.DataFrame({"doc_id":doc_ids, "true_codes":codes}).join(agg).reset_index(drop=True)
    )[['doc_id','true_codes','pred_labels']]


    
    
    #TODO use proper pandas col renaming
    pred_df.columns = [col.replace("doc_id","DocID").replace("pred_labels","PREDICTED").replace("true_codes","TARGET") for col in pred_df.columns]
    
    return pred_df


def perform_tiered_analysis(pred_df, column_category, fixed_sub_list=None):

    if fixed_sub_list == None:
        sub_list = pred_df[column_category].unique()
    else:
        sub_list = fixed_sub_list

    results = []
    for tier, code_list in tiers.items():                
        for sub in sub_list:
            print(f"-------------------------------{tier}-{sub}-------------------------------------------------")
            pred_df_age = pred_df[pred_df[column_category]==sub]
            acc,code_acc, prec, rec, f1, ham, avg_codes_truth, avg_codes_pred,counts, sum_codes_truth, sum_codes_pred, number_of_labels = evaluate_tier_codelevel(pred_df_age,code_list,"TARGET","PREDICTED")
            results.append({
                "Category": sub,
                "tier" : tier,
                "case_level_accuracy": acc,
                "code_accuracy": code_acc,
                "precision(micro)": prec,
                "recall(micro)": rec,
                "f1" : f1,
                "log_hamming_loss": ham,
                "average_codes_per_case(truth)": avg_codes_truth,
                "average_codes_per_case(preds)": avg_codes_pred,
                "count_codes_truth": sum_codes_truth,
                "count_codes_pred": sum_codes_pred,
                "number_of_labels": number_of_labels
            })
    
    df_results =  pd.DataFrame(results) 
    df_results["Analysis"] = column_category

    return df_results

def age_grouping(age):
    if age <= 18:
        return '0-18'
    elif age <= 35:
        return '19-35'
    elif age <= 50:
        return '36-50'
    elif age <= 65:
        return '51-65'
    elif age <= 80:
        return '66-80'
    else:
        return '81+'


def classify_svi(x):
    if pd.isna(x):
        return "Unknown"
    elif x < 0.25:
        return "Low"
    elif x < 0.50:
        return "Low-Med"
    elif x < 0.75:
        return "Med-High"
    else:
        return "High"


def export_graphs(metrics):
    print("Exporting graphs")
    for tier in metrics_df_all["tier"].unique():
        print(f"-------------------------------Graph: {tier}-------------------------------------------------")
        tier_metrics_df_all = metrics_df_all[metrics_df_all["tier"] == tier]

        for cat in tier_metrics_df_all["Analysis"].unique():
            sub = tier_metrics_df_all[tier_metrics_df_all["Analysis"] == cat]
            
            #TODO we shouldn't NaNs
            #TMP Hack
            # Drop NaNs and convert Category to string
            sub = sub.dropna(subset=["Category"])
            sub["Category"] = sub["Category"].astype(str)
            

            if cat == "Age_Group":
                #TMP Hack
                print("reordering")
                custom_order = ["0-18", "19-35", "36-50", "51-65", "66-80", "81+"]
                sub["Category"] = pd.Categorical(sub["Category"], categories=custom_order, ordered=True)
                sub = sub.sort_values("Category")
            
            fig, axes = plt.subplots(2, 2, figsize=(12, 8))
            fig.suptitle(f"Tier {tier} - Metrics by {cat}", fontsize=16)

            for ax, metric in zip(axes.flatten(), metrics):
                ax.bar(sub["Category"], sub[metric], color="blue")
                ax.set_title(metric)
                ax.set_ylabel("Value")
                ax.set_xlabel(cat)
                ax.set_xticklabels(sub["Category"], rotation=30)
            
            plt.tight_layout(rect=[0, 0, 1, 0.95])


            code_type_tmp = config["hyper_params"]["code_type"]
            filename = str(int(tier))
            filename = filename+"_"+f"{cat.lower().replace(' ', '_')}_metrics"
            filename = filename+"_"+code_type_tmp+".png"
            fig.savefig(path_output / filename, dpi=300, bbox_inches="tight")
            plt.close(fig)

def read_s3_pickle(s3_uri, use_cache=False):
    s3_uri = config[code_type]["fusion_predictions"]
    file_name = os.path.basename(s3_uri.replace("s3://", "", 1))

    if not use_cache:
        #TODO mode this inside create_fusion_prediction_parquet creation method if it's not used anywhere else
        print("Reading S3 pickle file: {}".format(config[code_type]["fusion_predictions"]))
        pickle_data = pd.read_pickle(config[code_type]["fusion_predictions"])
        print("Caching S3 pickle file: {}".format(path_cache / file_name))
        with open(path_cache / file_name, 'wb') as f:
            pickle.dump(pickle_data, f)

        
    else:
        print("Loading cached S3 pickle file: {}".format(path_cache / file_name))
        with open(path_cache / file_name, 'rb') as f:
            pickle_data = pickle.load(f)
        
    return pickle_data

if __name__ == "__main__":  
    
    cpt_results_dict = read_s3_pickle(config[code_type]["fusion_predictions"], use_cache=config["use_cache"]["fusion_prediction"])
    
    
    parquet_file = "{}-test.parquet".format(config["hyper_params"]["code_type"]).lower()
    if config["use_cache"]["parquet_file"]:
        print("Loading from cache Parquet file")
        pred_df = pd.read_parquet(path_output / parquet_file)
    else:
        pred_df = create_fusion_prediction_parquet(parquet_file, cpt_results_dict)
        pred_df.to_parquet(path_output / parquet_file)

    
    tiers = create_top_codes_tiers(config["hyper_params"]["method"])
    
    #Build EHR
    print("Merging Predictions with EHR Data")

    df_epic_ehr = create_ehr_df(config["ATTRIBUTES"]["path_Zip_Data_WA092025"], config["ATTRIBUTES"]["path_2020_Zip_Data092025"])

    pred_df = pd.merge(pred_df, df_epic_ehr, on='DocID', how='inner')
    pred_df.columns = [c.replace("_x","") for c in pred_df.columns]

    print("Merging Predictions with SVI Data")

    
    df_zip_to_svi = create_svi_df(config["SVI"]["path_2020_zip_to_svi_df1"])
    
    pred_df = pred_df.merge(df_zip_to_svi, on="PAT_ZIP", how="left")

    
    #Do analysis
    ##### OVERALL ANALYSIS
    results = []
    for tier,code_list in tiers.items():
        print(f"-------------------------------{tier}--------------------------------------------------")
        
        acc, code_acc, prec, rec, f1, ham, avg_codes_truth, avg_codes_pred,counts, sum_codes_truth, sum_codes_pred, number_of_labels = evaluate_tier_codelevel(pred_df,code_list,"TARGET","PREDICTED")
        results.append({
            "tier" : tier,
            "case_level_accuracy": acc,
            "code_accuracy": code_acc,
            "precision(micro)": prec,
            "recall(micro)": rec,
            "f1" : f1,
            "log_hamming_loss": ham,
            "average_codes_per_case(truth)": avg_codes_truth,
            "average_codes_per_case(preds)": avg_codes_pred,
            "count_codes_truth": sum_codes_truth,
            "count_codes_pred": sum_codes_pred,
            "number_of_labels": number_of_labels
        })
    df_results_overall = pd.DataFrame(results)
    df_results_overall["Analysis"] = "Overall_Analysis"

    
    #####AGE ANALYSIS
    column_category = 'age_group'
    pred_df[column_category] = pred_df['age'].apply(age_grouping)

    df_results_age = perform_tiered_analysis(pred_df, column_category)
   

    ##### GENDER ANALYSIS
    column_category = 'SEX'

    df_results_sex = perform_tiered_analysis(pred_df, column_category, fixed_sub_list=['Female', 'Male'])
    
    #####SVI_Overall ANALYSIS
    column_category = 'SVI_Group_Overall'

    pred_df[column_category] = pred_df["SVI_overall"].apply(classify_svi)

    df_results_svi_group_overall = perform_tiered_analysis(pred_df, column_category)

    
    #####SVI_Race ANALYSIS
    column_category = 'SVI_Group_Race'

    pred_df[column_category] = pred_df["SVI_race"].apply(classify_svi)

    df_results_svi_race = perform_tiered_analysis(pred_df, column_category)
    
    #### Exporting Metrics
    metrics_df_all = pd.concat([df_results_overall, df_results_age, df_results_sex, df_results_svi_group_overall, df_results_svi_race], ignore_index=True)

    metrics_df_all.to_csv(path_output / "metrics_summary_{}_{}.csv".format(config["hyper_params"]["code_type"], config["hyper_params"]["method"]), index=False)


    ####### Exporting Graphs

    metrics = ["precision(micro)", "recall(micro)", "f1", "count_codes_truth"]
    export_graphs(metrics)


    tmp = ""

    # %%
import random
import pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt
from scipy.stats import chi2_contingency
import numpy as np
from sklearn.preprocessing import MultiLabelBinarizer
from IPython.display import display
from collections import Counter
import itertools
import numpy as np
import seaborn as sns
import json
from colorama import Fore, Style
from scipy.special import rel_entr
import pyarrow.parquet as pq
from pathlib import Path
import os
import yaml
import shutil
import time
import pickle
import argparse

from util.util_timing import ProcessTimer

#####
### On Full dataset needs to run on `ml.g6.12xlarge`
#####

import logging
from tqdm import tqdm

# Basic logging configuration
logging.basicConfig(level=logging.INFO, 
                    format='%(asctime)s - %(levelname)s - %(message)s',handlers=[
                        logging.StreamHandler()  # Also print
                        ])

logging.info("STARTING ANALSYSIS SCRIPT")

# Parse command line arguments
parser = argparse.ArgumentParser(description='Run data split chronological analysis')
parser.add_argument('--output-dir', '-o', type=str, default=None, help='Output directory path for results')
args = parser.parse_args()




# nohup python data_processing_script.py > processing.log 2>&1 &

script_dir = os.path.dirname(os.path.abspath(__file__))

path_config = os.path.join(script_dir, "config.yml")

with open(path_config, "r") as file:
    config = yaml.safe_load(file)




# Initialize the process timer
process_timer = ProcessTimer()

# %%


# MAX_TRUTH_ROWS = 10_000
MAX_TRUTH_ROWS = 1_000



code_type = config["code_type"]

path_output = Path(script_dir, "..", config["results"]["output_dir"], code_type, config["analysis_name"])
output_dir_override = args.output_dir



TEST_MODE = False

if output_dir_override is not None:
    path_output = Path(output_dir_override)
else:
    #Means we're running in vs code debugger so in test mode
    TEST_MODE = True
    path_output = Path(script_dir, '../tmp_output/test_data_split_chrono/')
    if path_output.exists():
        shutil.rmtree(path_output)
        logging.info(f"Removed existing directory: {path_output}")



path_output.mkdir(parents=True, exist_ok=True)



path_icd_cm_code_details = Path(script_dir, '../code_descriptions/icd_cm_code_details/')
path_cpt_code_details = Path(script_dir, '../code_descriptions/cpt_2023_description.csv')



if config['code_type'] == 'CPT':
    LABEL_COL='FINAL_PROC_CODE'
    # path_train = path_deepayan_cpt_train_non_tok
    # path_test = path_deepayan_cpt_test_non_tok
    path_train = config['data']['cpt']['path_train']
    path_test = config['data']['cpt']['path_test']
elif config['code_type'] == 'CM':
    LABEL_COL='FINAL_CM'
    path_train = config['data']['cm']['path_train']
    path_test = config['data']['cm']['path_test']
else:
    raise ValueError("code Type can only be CM or CPT'")






# %%
COL_VISIT_DATE = 'VISIT_DATE'

# %%
# Create a dataframe with all the CM Codes



def export_dataframe_to_parquet(df, path_output, filename, ):
    logging.info(f"Exporting {filename} to parquet...")
    file_path = path_output / f'{filename}.parquet'
    df.to_parquet(file_path)
    

    # Extract the path after "/GIT/" for cleaner logging
    if "GIT" in str(file_path):
        display_path = str(file_path).split("GIT", 1)[1]
    else:
        display_path = str(file_path)
    
    logging.info(f"Exported {filename} to: {display_path}")
    
    return file_path

def load_code_details(path_icd_cm_code_details, path_cpt_code_details):
    """
    Load and combine ICD CM and CPT code descriptions from CSV files.
    
    Args:
        path_icd_cm_code_details: Path to directory containing ICD CM CSV files
        path_cpt_code_details: Path to CPT code descriptions CSV file
        
    Returns:
        pd.DataFrame: Combined code details with columns ['code', 'description', 'CodeType', 'category']
    """
    # Load ICD CM code descriptions from multiple CSV files
    csv_files = list(path_icd_cm_code_details.glob('*.csv'))
    df_icd_cm_code_details = pd.concat([pd.read_csv(f) for f in csv_files], ignore_index=True)
    df_icd_cm_code_details['CodeType'] = 'CM'
    df_icd_cm_code_details.rename(columns={'subchapter': 'category'}, inplace=True)
    logging.info(f"Loaded {len(csv_files)} CSV files into df_icd_cm_code_details. Shape: {df_icd_cm_code_details.shape}")

    # Load CPT code descriptions from CSV
    df_cpt_code_details = pd.read_csv(path_cpt_code_details)
    df_cpt_code_details['CodeType'] = 'CPT'
    df_cpt_code_details.rename(columns={'desc': 'description'}, inplace=True)
    logging.info(f"Loaded CPT code descriptions. Shape: {df_cpt_code_details.shape}")

    # Concatenate CM and CPT code details, keeping only specified columns
    df_code_details = pd.concat([df_icd_cm_code_details, df_cpt_code_details], ignore_index=True)
    df_code_details = df_code_details[['code', 'description', 'CodeType', 'category']]
    
    return df_code_details

# Call the function
df_code_details = load_code_details(path_icd_cm_code_details, path_cpt_code_details)





# %% [markdown]
# # LOADING DATA



# %%


# Method 2: Using PyArrow for more efficient partial reading
def read_parquet_batches(file_path, batch_size=1000, max_batches=1):
    """Read parquet file in batches - more memory efficient"""
    
    
    # Open the parquet file
    parquet_file = pq.ParquetFile(file_path)
    
    # Read in batches
    batches = []
    for i, batch in enumerate(parquet_file.iter_batches(batch_size=batch_size)):
        if i >= max_batches:
            break
        batches.append(batch.to_pandas())
    
    # Combine batches
    if batches:
        return pd.concat(batches, ignore_index=True)
    else:
        return pd.DataFrame()

# Method 3: Get file info without reading data
def get_parquet_info(file_path):
    """Get metadata about parquet file without reading the data"""
    
    
    logging.info("Getting parquet file metadata...")
    parquet_file = pq.ParquetFile(file_path)
    
    logging.info(f"Number of rows: {parquet_file.metadata.num_rows}")
    logging.info(f"Number of columns: {parquet_file.metadata.num_columns}")
    logging.info(f"File size: {parquet_file.metadata.serialized_size} bytes")
    
    # Print the full schema without truncation
    logging.info("Schema:")
    logging.info("=" * 50)
    schema = parquet_file.schema
    for i in range(len(schema.names)):
        column_name = schema.names[i]
        column_type = schema.to_arrow_schema().field(i).type
        logging.info(f"Column {i}: {column_name} ({column_type})")
    logging.info("=" * 50)
  
    return parquet_file.metadata





# %%
# ADMISSION_DATE, VISIT_DATE, DISCHARGE_DATE

# %%


def load_train_test_data(path_train, path_test, test_mode=True, max_rows=1000):
    """
    Load training and test datasets from parquet files.
    
    Args:
        path_train (str): Path to training data parquet file
        path_test (str): Path to test data parquet file  
        test_mode (bool): If True, load only a sample of data for testing
        max_rows (int): Maximum number of rows to load in test mode
        
    Returns:
        tuple: (df_train, df_test) - DataFrames containing the loaded data
    """
    process_timer.start_timing()

    
    if test_mode:
        logging.info(f"TEST MODE ON - Loading dataset with sample size: {max_rows}")
        try:
            df_train = read_parquet_batches(path_train, batch_size=max_rows, max_batches=1)
            df_test = read_parquet_batches(path_test, batch_size=max_rows, max_batches=1)
        except Exception as e:
            logging.info(f"Batch reading failed: {e}. Trying with regular pandas read...")
            df_train = pd.read_parquet(path_train).head(max_rows)
            df_test = pd.read_parquet(path_test).head(max_rows)
    else:
        logging.info('Loading FULL Datasets')
        df_train = pd.read_parquet(path_train)
        df_test = pd.read_parquet(path_test)

    process_timer.stop_timing('load_train_test_data')
    logging.info(f"Train shape: {df_train.shape}")
    logging.info(f"Test shape: {df_test.shape}")
    
    return df_train, df_test



# %%
# df_truth_train.columns

# %%

# Only rename columns that exist in the DataFrame
def rename_columns_if_exists(df, column_mapping):
    """
    Rename columns in df according to column_mapping, only if they exist in df.
    Returns the updated DataFrame.
    """

    # Check which columns exist before renaming

    columns_to_rename = {old: new for old, new in column_mapping.items() if old in df.columns}
    if columns_to_rename:
        df = df.rename(columns=columns_to_rename)
        logging.info(f"Renamed columns: {columns_to_rename}")
    else:
        logging.info("No matching columns found to rename")

    
    return df







def add_year_month_column(df, date_col=COL_VISIT_DATE, new_col='year_month'):
    """
    Adds a year_month column to the DataFrame based on the specified date column.
    """
    df[new_col] = pd.to_datetime(df[date_col]).dt.strftime('%Y-%m')
    return df




# %%

def analyse_splits(df, split_col, column_date):
    split_chrono_dict = {}
    for split in ['train', 'val', 'test']:
        split_df = df[df[split_col] == split]
        split_chrono_dict[split] = {}
        if not split_df.empty:
            split_chrono_dict[split]['first_date'] = split_df[column_date].min()
            split_chrono_dict[split]['last_date'] = split_df[column_date].max()
            split_chrono_dict[split]['total_rows'] = split_df.shape[0]
            split_chrono_dict[split]['total_dataset_perc'] = round((split_df.shape[0] / df.shape[0]) * 100, 2)

    return pd.DataFrame.from_dict(split_chrono_dict, orient='index')




def merge_label_appearance_with_description(label_appearance_df):
    """
    Merge label_appearance_df with code descriptions.
    Adds the 'description' column from df_code_details based on matching codes.
    """
    # Reset index to make the codes a regular column for merging
    df_with_codes = label_appearance_df.reset_index()
    
    # Get the name of the index column (it might not be 'index')
    index_col_name = df_with_codes.columns[0]  # First column after reset_index is the former index
    df_with_codes.rename(columns={index_col_name: 'code'}, inplace=True)
    
    # Merge on the 'code' column
    merged_df = df_with_codes.merge(
        df_code_details[['code', 'description']],
        on='code',
        how='left'
    )
    
    # Set the code back as index
    merged_df = merged_df.set_index('code')
    
    # Move 'description' column to the first position
    cols = merged_df.columns.tolist()
    if 'description' in cols:
        cols.insert(0, cols.pop(cols.index('description')))
        merged_df = merged_df[cols]
    return merged_df

# %% [markdown]
# ### Identifying any duplicates

# %%
# Find rows in df_truth with duplicate ACCOUNT_ID values
def find_duplicate_account_ids(df, account_col='ACCOUNT_ID'):
    """
    Find rows with duplicate ACCOUNT_ID values in the DataFrame.
    
    Args:
        df (pd.DataFrame): DataFrame to check for duplicates
        account_col (str): Name of the account ID column to check for duplicates
        
    Returns:
        pd.DataFrame: DataFrame containing all rows with duplicate account IDs
    """
    duplicate_account_ids = df[df.duplicated(subset=[account_col], keep=False)]
    return duplicate_account_ids



# %%
# Count how often each label in df_truth[LABEL_COL] occurs in each month (df_truth['year_month'])
def calc_label_count_per_month(df, label_col, time_col='year_month'):
    """
    Returns a DataFrame indexed by time_col (e.g., year_month), columns as labels, values as counts of each label per month.
    """
    logging.info(f"Counting labels per month for column: {label_col}")
    # Flatten to (month, label) pairs

    process_timer.start_timing()

    records = []
    for i, (_, row) in enumerate(df.iterrows()):
        percentage = (i/len(df)*100)
        if percentage % 5 == 0:  # Log progress every 5%
            logging.info(f"Processing row {i}/{len(df)} ({percentage:.1f}%)")
        month = row[time_col]
        labels = row[label_col]
        for label in labels:
            records.append((month, label))
    # Create DataFrame and count
    df_flat = pd.DataFrame(records, columns=[time_col, 'label'])
    label_counts = df_flat.groupby([time_col, 'label']).size().unstack(fill_value=0)


    process_timer.stop_timing('calc_label_count_per_month')

    return label_counts



# %% [markdown]
# ## First/Last Appearances of Codes

# %%
def get_label_first_last_appearance(label_counts_per_month_original):
    """
    For each label, returns the first year_month where it appears (>0 count)
    and the last year_month where it ceases to appear (>0 count).
    Returns a DataFrame with columns: 'first_appearance', 'last_appearance'
    """
    result = {}
    label_counts_per_month = label_counts_per_month_original.copy()
    label_counts_per_month['percentage_timeline'] = (np.arange(len(label_counts_per_month)) / (len(label_counts_per_month) - 1)) * 100
    for label in label_counts_per_month.columns:
        label_counts = label_counts_per_month[label]
        nonzero_months = label_counts[label_counts > 0].index
        if len(nonzero_months) > 0:
            first_month = nonzero_months[0]
            last_month = nonzero_months[-1]
            result[label] = {
            'first_appearance': first_month,
            'last_appearance': last_month,
            'first_appearance_percentage_timeline': label_counts_per_month.loc[first_month, 'percentage_timeline'],
            'last_appearance_percentage_timeline': label_counts_per_month.loc[last_month, 'percentage_timeline'],
            }
        else:
            result[label] = {
            'first_appearance': None,
            'last_appearance': None,
            'first_appearance_percentage_timeline': None,
            'last_appearance_percentage_timeline': None,
            }
    ret = pd.DataFrame(result).T
    ret.index.name = 'code'
    return ret





# %%
def calc_sorted_label_count_support(df, label_col):
    """
    Computes the counts of each label in df[label_col].
    This is equal to support (ie: how many charts does label A appear in) since a chart can contain at most a label only once
    Returns a dictionary: {label: count}
    """
    process_timer.start_timing()
    all_labels = list(itertools.chain.from_iterable(df[label_col]))
    label_counts = Counter(all_labels)
    ret = pd.DataFrame.from_dict(label_counts, orient='index', columns=['Count']).sort_values('Count', ascending=False)
    process_timer.stop_timing('calc_sorted_label_count_support')
    return ret






def get_top_n_labels_per_month(df_truth_chart_level_label_freqs_per_month, n=10):
    """Returns a DataFrame with the top n labels for each month and their frequencies."""
    top_labels_per_month = {}
    for month, row in df_truth_chart_level_label_freqs_per_month.iterrows():
        top_labels = row.sort_values(ascending=False).head(n)
        top_labels_per_month[month] = top_labels
    # Convert to DataFrame: index=month, columns=rank (1,2,...,n), values=label names and frequencies
    top_labels_df = pd.DataFrame({month: top_labels.index.tolist() for month, top_labels in top_labels_per_month.items()}, index=[f'Top_{i+1}' for i in range(n)]).T
    top_freqs_df = pd.DataFrame({month: top_labels.values.tolist() for month, top_labels in top_labels_per_month.items()}, index=[f'Top_{i+1}_freq' for i in range(n)]).T
    return top_labels_df, top_freqs_df




# %%
# Chi-squared analysis

#create one-hot encoding for multilabel column for ChiSquared Analysis
def multilabel_onehot(df, label_col):
    """
    One-hot encodes a multilabel column using MultiLabelBinarizer.
    Returns the label_df (one-hot DataFrame) and the fitted MultiLabelBinarizer.
    """
    mlb = MultiLabelBinarizer()
    label_matrix = mlb.fit_transform(df[label_col])
    label_df = pd.DataFrame(label_matrix, columns=mlb.classes_)
    return label_df, mlb

def compute_chi2_groupa_groupb(df, label_col, split_col, group_a='train', group_b='test'):
    """
    Computes chi-squared test between train and test splits for multilabel data.
    Returns: chi2, p, degrees_of_freedom, expected
    """
    logging.info('Starting Chi-squared analysis between Train and Test splits')
    label_groupa_groupb_df, mlb = multilabel_onehot(df, label_col)

    df = pd.concat([df, label_groupa_groupb_df], axis=1)

    group_a_sum = df[df[split_col] == group_a][mlb.classes_].sum()
    group_b_sum = df[df[split_col] == group_b][mlb.classes_].sum()

    contingency = pd.DataFrame({group_a: group_a_sum, group_b: group_b_sum}).T
    contingency = contingency.loc[:, (contingency != 0).any(axis=0)]
    contingency_array = contingency.values.astype(int)

    chi2, p, degrees_of_freedom, expected = chi2_contingency(contingency_array)
    return chi2, p, degrees_of_freedom, expected





def compute_label_percentage_wrt_total_labels(df, label_col):
    """
    Computes the percentage of each label in df[label_col] relative to the total number of labels in the column.
    Returns a dictionary: {label: percentage}
    """
    all_labels = list(itertools.chain.from_iterable(df[label_col]))
    label_counts = Counter(all_labels)
    total_labels = sum(label_counts.values())
    label_percentages = {label: (count / total_labels) * 100 for label, count in label_counts.items()}
    return pd.DataFrame.from_dict(label_percentages, orient='index', columns=['Percentage']).sort_values('Percentage', ascending=False)
    




def merge_train_test_label_percentages(train_label_percentages_df, test_label_percentages_df):
    """
    Merge train and test label percentages DataFrames on label names (index),
    and compute the difference (train - test) for each label.
    Returns the merged DataFrame.
    """
    merged = train_label_percentages_df.join(
        test_label_percentages_df, 
        lsuffix='_train', 
        rsuffix='_test'
    )
    merged['Percentage_diff'] = (
        merged['Percentage_train'].fillna(0) - 
        merged['Percentage_test'].fillna(0)
    )
    return merged






# %% [markdown]
# ### Labels not present in Train and Test

# %%
def get_labels_in_groupb_not_in_groupa(group_a_counts_df, group_b_counts_df, group_a_name='Group A', group_b_name='Group B'):
    """
    Returns a dictionary of labels present in group_b but not in group_a, with their counts.
    
    Args:
        group_a_counts_df: DataFrame with labels as index and 'Count' column
        group_b_counts_df: DataFrame with labels as index and 'Count' column
    """
    groupa_all_labels_present = set(group_a_counts_df.index)
    groupb_all_labels_present = set(group_b_counts_df.index)
    labels_in_groupb_not_in_groupa = list(groupb_all_labels_present - groupa_all_labels_present)
    
     # Create dictionary with counts from group_b DataFrame
    counts_labels_in_groupb_not_in_groupa = {}
    for label in labels_in_groupb_not_in_groupa:
        try:
            # Try to get the count value for this label
            count_value = group_b_counts_df.loc[label, 'Count']
            counts_labels_in_groupb_not_in_groupa[label] = int(count_value)
        except (KeyError, IndexError) as e:
            logging.info(f"Warning: Could not find count for label '{label}': {e}")
            continue
    
    ret_df = pd.DataFrame.from_dict(counts_labels_in_groupb_not_in_groupa, orient='index', columns=['Count']).sort_values('Count', ascending=False)
    ret_df.rename(columns={'Count': f'Count_in_{group_b_name}'}, inplace=True)
    
    return ret_df



def compute_kl_divergence_between_splitb_to_splita(df_splita, df_splitb, label_col, epsilon=1e-10):
    """
    Compute KL divergence between label distributions in test and train splits.
    Returns the KL divergence value.
    """

    logging.info('Starting KL divergence analysis between Train and Test splits')
    # same as df output - calc_sorted_label_count_support
    all_splita_labels = list(itertools.chain.from_iterable(df_splita[label_col]))
    all_splita_unique_label_counter = Counter(all_splita_labels)
    all_splita_unique_label = all_splita_unique_label_counter.keys()

    all_splitb_labels = list(itertools.chain.from_iterable(df_splitb[label_col]))
    all_splitb_unique_label_counter = Counter(all_splitb_labels)
    all_splitb_unique_label = all_splitb_unique_label_counter.keys()

    all_labels = sorted(set(all_splita_unique_label) | set(all_splitb_unique_label))

    def compute_label_distribution(unique_label_counts, label_col, all_labels):
        """Return a probability distribution (as np.array) over all_labels for the given df[label_col]."""

        total = sum(unique_label_counts.values())
        probs = np.array([unique_label_counts.get(label, 0) / total + epsilon for label in all_labels])
        # Normalize to sum to 1
        probs = probs / probs.sum()
        return probs

    splita_dist = compute_label_distribution(all_splita_unique_label_counter, label_col, all_labels)
    splitb_dist = compute_label_distribution(all_splitb_unique_label_counter, label_col, all_labels)
    kl_div = np.sum(rel_entr(splitb_dist, splita_dist))
    return kl_div



# %%

def calc_jaccard_distance(df_splita, df_splitb, label_col=LABEL_COL):
    """
    Calculate the Jaccard distance between the sets of unique labels in two DataFrames.
    
    Jaccard distance = 1 - Jaccard similarity
    Jaccard similarity = |A ∩ B| / |A ∪ B|
    
    Args:
        df_splita: First DataFrame
        df_splitb: Second DataFrame  
        label_col: Column name containing the labels (list of labels per row)
        
    Returns:
        float: Jaccard distance (0 = identical sets, 1 = completely different sets)
    """
    logging.info('Starting Jaccard distance analysis between Train and Test splits')
    # Extract all unique labels from each split
    all_labels_a = set(itertools.chain.from_iterable(df_splita[label_col]))
    all_labels_b = set(itertools.chain.from_iterable(df_splitb[label_col]))
    
    # Calculate intersection and union
    intersection = all_labels_a.intersection(all_labels_b)
    union = all_labels_a.union(all_labels_b)
    
    # Calculate Jaccard similarity
    if len(union) == 0:
        jaccard_similarity = 1.0  # Both sets are empty
    else:
        jaccard_similarity = len(intersection) / len(union)
    
    # Calculate Jaccard distance
    jaccard_distance = 1 - jaccard_similarity
    

    # Interpretation:
    # Jaccard distance = 0: The two splits have identical sets of labels
    # Jaccard distance = 1: The two splits have completely different labels (no overlap)
    # Values between 0 and 1: Indicate the degree of difference between the label sets
    #
    logging.info(f"Labels in split A: {len(all_labels_a)}")
    logging.info(f"Labels in split B: {len(all_labels_b)}")
    logging.info(f"Labels in intersection: {len(intersection)}")
    logging.info(f"Labels in union: {len(union)}")
    # logging.info(f"Jaccard similarity: {jaccard_similarity:.4f}")
    logging.info(f"Jaccard distance: {jaccard_distance:.4f}")
    
    return jaccard_distance




# %%


# %%

# Example looking up chat support/count for a label
# display(df_truth_labels_count_support_sorted.loc['99213'])

# %%

def save_tuple(tuple_to_save, path_output, file_name='volatility_tuple.pkl'):
    """
    Save volatility analysis tuple (data and min stat value) to a pickle file.
    
    Args:
        volatility_tuple: Tuple containing (volatility_filtered_data, volatility_min_stat_value)
        path_output: Path object where the pickle file should be saved
    """
    with open(path_output / file_name, 'wb') as f:
        pickle.dump(tuple_to_save, f)
    logging.info(f"Tuple saved to: {path_output / file_name}")


def calc_label_level_label_freq_per_month(label_counts_per_month):
    """
    Calculate label-level frequencies as percentage of each label relative to all labels for each month.
    
    Parameters:
    - label_counts_per_month: DataFrame with shape (month x labels) containing counts
    - df: Not used in this implementation, kept for compatibility
    - time_col: Not used in this implementation, kept for compatibility
    
    Returns:
    - DataFrame with same shape as input but with percentages instead of counts
    """
    # Calculate row-wise percentages (each month sums to 100%)
    process_timer.start_timing()
    label_frequencies_per_month = label_counts_per_month.div(label_counts_per_month.sum(axis=1), axis=0) * 100
    process_timer.stop_timing('calc_label_level_label_freq_per_month')
    return label_frequencies_per_month

def calc_chart_level_label_freq_per_month(label_counts_per_month, df, time_col='year_month'):
    """
    Calculate label frequencies from label counts by dividing by total charts per month.
    
    Args:
        label_counts_per_month: DataFrame with counts of each label per month
        df: Original DataFrame to get chart counts per month
        time_col: Time column name
    
    Returns:
        DataFrame with label frequencies (proportions) per month
    """
    process_timer.start_timing()
    # Get total number of charts per month
    charts_per_month = df.groupby(time_col).size()
    
    # Divide counts by total charts per month to get frequencies
    label_frequencies = label_counts_per_month.div(charts_per_month, axis=0)
    process_timer.stop_timing('calc_chart_level_label_freq_per_month')
    return label_frequencies









if __name__ == "__main__":  

    # Start timing the analysis
    analysis_start_time = time.time()
    logging.info(f"Starting main analysis at: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    #Export CONFIG to output folder
    shutil.copy2(path_config, path_output)

    metadata = get_parquet_info(path_train)

    logging.info("\n" + "="*50)

    df_truth_train, df_truth_test = load_train_test_data(
        path_train=path_train, 
        path_test=path_test, 
        test_mode=TEST_MODE, 
        max_rows=MAX_TRUTH_ROWS
    )
    logging.info(f"Train shape: {df_truth_train.shape}")
    logging.info(f"Test shape: {df_truth_test.shape}")

    # VISIT_DATE

    column_mapping = {
        # 'DATE_CREATED': 'DateService',
        # 'TRAIN_TEST': 'train_test',
        # 'FINAL_CM': 'Final_CM',
        # 'FINAL_PROC_CODE': 'Final_CPT'
    }


    df_truth_train = rename_columns_if_exists(df_truth_train, column_mapping)
    df_truth_test = rename_columns_if_exists(df_truth_test, column_mapping)
    logging.info(f"Train columns: {df_truth_train.columns.tolist()}")
    logging.info(f"Test columns: {df_truth_test.columns.tolist()}")

    df_truth_train['TRAIN_TEST'] = 'train'
    df_truth_test['TRAIN_TEST'] = 'test'

    df_truth_train = add_year_month_column(df_truth_train, date_col=COL_VISIT_DATE, new_col='year_month')
    df_truth_test = add_year_month_column(df_truth_test, date_col=COL_VISIT_DATE, new_col='year_month')

    #TODO maybe do that from the start to get a df_truth file instead of keeping the two if it's not too big to handle

    df_truth_train_test = pd.concat([df_truth_train, df_truth_test], ignore_index=True)
    df_truth = df_truth_train_test


    if TEST_MODE:
        export_dataframe_to_parquet(df_truth, path_output, 'df_truth')
        export_dataframe_to_parquet(df_truth_train, path_output, 'df_truth_train')
        export_dataframe_to_parquet(df_truth_test, path_output, 'df_truth_test')



    ###### ANALYSIS ######

    
    ###### SPLIT ANALYSIS
    result_df_split_analysis = analyse_splits(df_truth, split_col='TRAIN_TEST', column_date=COL_VISIT_DATE)
    export_dataframe_to_parquet(result_df_split_analysis, path_output, 'result_df_split_analysis')
    

    ###### DUPLICATES
    result_df_duplicate_account_ids = find_duplicate_account_ids(df_truth)
    export_dataframe_to_parquet(result_df_duplicate_account_ids, path_output, 'result_df_duplicate_account_ids')
    
    
    ###### LABEL COUNT PER MONTH

    
    df_truth_label_counts_per_month = calc_label_count_per_month(df_truth, LABEL_COL, time_col='year_month')
    export_dataframe_to_parquet(df_truth_label_counts_per_month, path_output, 'df_truth_label_counts_per_month')

   
 
    ###### LABEL FIRST / LAST APPEARANCE
    df_label_first_last_appearance = get_label_first_last_appearance(df_truth_label_counts_per_month)
    df_label_first_last_appearance = merge_label_appearance_with_description(df_label_first_last_appearance)
    export_dataframe_to_parquet(df_label_first_last_appearance, path_output, 'df_label_first_last_appearance')


    

    ###### CHART LEVEL FREQUENCIES PER MONTH
    df_truth_chart_level_label_freqs_per_month = calc_chart_level_label_freq_per_month(df_truth_label_counts_per_month, df_truth, time_col='year_month')
    export_dataframe_to_parquet(df_truth_chart_level_label_freqs_per_month, path_output, 'df_truth_chart_level_label_freqs_per_month')
    

    ###### LABEL LEVEL FREQUENCIES PER MONTH
    df_truth_label_level_label_freqs_per_month = calc_label_level_label_freq_per_month(df_truth_label_counts_per_month)
    export_dataframe_to_parquet(df_truth_label_level_label_freqs_per_month, path_output, 'df_truth_label_level_label_freqs_per_month')

    


    ###### TOP N LABELS PER MONTH
    top_labels_df, top_freqs_df = get_top_n_labels_per_month(df_truth_chart_level_label_freqs_per_month, n=10)
    export_dataframe_to_parquet(top_labels_df, path_output, 'df_top_labels_per_month')
    export_dataframe_to_parquet(top_freqs_df, path_output, 'df_top_freqs_per_month')



    ###### TRAIN / TEST ANALYSIS ###### 

    ######### TRAIN TEST SUPPORT HISTOGRAMS
    df_train_label_count_support_df = calc_sorted_label_count_support(df_truth_train, LABEL_COL)
    export_dataframe_to_parquet(df_train_label_count_support_df, path_output, 'df_train_label_count_support')


    df_test_label_count_support = calc_sorted_label_count_support(df_truth_test, LABEL_COL)
    export_dataframe_to_parquet(df_test_label_count_support, path_output, 'df_test_label_count_support')



    train_label_percentages_df = compute_label_percentage_wrt_total_labels(df_truth_train, LABEL_COL)
    test_label_percentages_df = compute_label_percentage_wrt_total_labels(df_truth_test, LABEL_COL)

    label_percentages_merged = merge_train_test_label_percentages(train_label_percentages_df, test_label_percentages_df)


    label_percentages_merged_sorted_by_percentage_diff = label_percentages_merged.reindex(label_percentages_merged['Percentage_diff'].abs().sort_values(ascending=False).index)
    export_dataframe_to_parquet(label_percentages_merged_sorted_by_percentage_diff, path_output, 'label_percentages_merged_sorted_by_percentage_diff')
    
    

    label_percentages_merged_sorted_by_train = label_percentages_merged.sort_values('Percentage_train', ascending=False)
    export_dataframe_to_parquet(label_percentages_merged_sorted_by_train, path_output, 'label_percentages_merged_sorted_by_train')

    

    # %%
    # Get the list of labels in train_label_percentages_df sorted by decreasing percentage
    # labels_sorted_by_percentage = train_label_percentages_df.sort_values('Percentage', ascending=False).index.tolist()


    ######### LABELS IN TRAIN BUT NOT IN TEST / VICE VERSA
    group_a_name='Train'
    group_b_name='Test'
    logging.info(f"Labels in {group_b_name} but not in {group_a_name}:")
    counts_labels_in_test_not_in_train_df = get_labels_in_groupb_not_in_groupa(df_train_label_count_support_df, df_test_label_count_support, group_a_name=group_a_name, group_b_name=group_b_name)
    counts_labels_in_test_not_in_train_df = merge_label_appearance_with_description(counts_labels_in_test_not_in_train_df)
    counts_labels_in_test_not_in_train_df.index.name = f'Labels NOT present in {group_a_name}'


    # export_dataframe_to_parquet(counts_labels_in_test_not_in_train_df, path_output, f'counts_labels_in_test_not_in_train_df')
    


    group_a_name='Test'
    group_b_name='Train'
    logging.info(f"Labels in {group_b_name} but not in {group_a_name}:")
    counts_labels_in_train_not_in_test_df = get_labels_in_groupb_not_in_groupa(df_test_label_count_support, df_train_label_count_support_df, group_a_name=group_a_name, group_b_name=group_b_name)
    counts_labels_in_train_not_in_test_df = merge_label_appearance_with_description(counts_labels_in_train_not_in_test_df)
    counts_labels_in_train_not_in_test_df.index.name = f'Labels NOT present in {group_a_name}'


    # export_dataframe_to_parquet(counts_labels_in_train_not_in_test_df, path_output, f'counts_labels_in_train_not_in_test_df')
    save_tuple((counts_labels_in_test_not_in_train_df, counts_labels_in_train_not_in_test_df), path_output, file_name='label_missing_in_train_or_test.pkl')
    





    ############## CHI2, KL DIVERGENCE, JACCARD DISTANCE BETWEEN TRAIN AND TEST SPLITS ##############
    
    


    kl_div = compute_kl_divergence_between_splitb_to_splita(df_splita=df_truth_train, df_splitb=df_truth_test, label_col=LABEL_COL)
    save_tuple((kl_div), path_output, file_name='result_kl_div_distance.pkl')
    

    jaccard_dist = calc_jaccard_distance(df_splita=df_truth_train, df_splitb=df_truth_test, label_col=LABEL_COL)
    save_tuple((jaccard_dist), path_output, file_name='result_jaccard_distance.pkl')

    if config['code_type'] == 'CPT':    
        # chi2, p, degrees_of_freedom, expected = compute_chi2_groupa_groupb(df_truth_train_test, split_col='TRAIN_TEST', label_col=LABEL_COL)
        chi_results = compute_chi2_groupa_groupb(df_truth_train_test, split_col='TRAIN_TEST', label_col=LABEL_COL)
        save_tuple(chi_results, path_output, file_name='result_chi_results.pkl')
    else:
        logging.warning("Skipping Chi-squared analysis for non-CPT code type")

    # Log the total analysis time
    analysis_end_time = time.time()
    total_analysis_time = analysis_end_time - analysis_start_time
    
    
    # Display process timing in pretty JSON format ordered by values


    # Call the function at the end of main execution
    process_timer.log_process_timing_summary()
    logging.info(f"Finished Running analysis - Total time: ({total_analysis_time/60:.2f} minutes)")



    # %%
import yaml
import json
import pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt
from scipy.stats import chi2_contingency
import numpy as np
from sklearn.preprocessing import MultiLabelBinarizer
from IPython.display import display
from collections import Counter
import itertools
import numpy as np
import seaborn as sns
import json
from colorama import Fore, Style
from scipy.special import rel_entr
import pyarrow.parquet as pq
import pickle
import random
import pandas as pd
import time

# %%

path_repo = Path("/home/sagemaker-user/user-default-efs/klevacher/GIT/Optum-Real-Coding-Intelligence/")



path_analysis = Path('')
path_config = Path("./config.yml")

###### ONLY FOR TEST PURPOSES

# path_analysis = Path(path_repo / 'tmp_output/data_split_chronological/full5_2025_11_11_v1_CM_2025_11_13_16_14')
path_analysis = Path(path_repo / 'tmp_output/test_data_split_chrono')
path_config = Path(path_analysis / "config.yml")

###### 


print(f'loading file {path_config}')
with open(path_config, 'r') as file:
    config = yaml.safe_load(file)

print('#'*5+'CONFIGURATION AS IT WAS RUN')
print(json.dumps(config, indent=4))

analysis_start_time = time.time()





# %%


df_split_analysis = pd.read_parquet(path_analysis / 'result_df_split_analysis.parquet')
df_split_analysis.head()

# %%
df_duplicate_account_ids = pd.read_parquet(path_analysis / 'result_df_duplicate_account_ids.parquet') 
if not df_duplicate_account_ids.empty:
        print(f"Number of rows with duplicate ACCOUNT_ID: {df_duplicate_account_ids.shape[0]}")
        display(df_duplicate_account_ids)
else:
    print("No duplicate ACCOUNT_ID values found.")

# %%
df_label_first_last_appearance = pd.read_parquet(path_analysis / 'df_label_first_last_appearance.parquet') 



# %%
THRESHOLD_LAST_APPEARANCE_EARLY = 50
THRESHOLD_FIRST_APPEARANCE_LATE = 50

print("Labels which disappear early:")
label_which_disappear_early = df_label_first_last_appearance[df_label_first_last_appearance['last_appearance_percentage_timeline'] < THRESHOLD_LAST_APPEARANCE_EARLY]
label_which_disappear_early = label_which_disappear_early.sort_values('last_appearance_percentage_timeline', ascending=True)

display(label_which_disappear_early[['description', 'first_appearance', 'last_appearance', 'last_appearance_percentage_timeline']].head(20))

print("Labels which appear late:")
label_appears_late = df_label_first_last_appearance[df_label_first_last_appearance['first_appearance_percentage_timeline'] > THRESHOLD_FIRST_APPEARANCE_LATE]
label_appears_late = label_appears_late.sort_values('first_appearance_percentage_timeline', ascending=False)
display(label_appears_late[['description', 'first_appearance', 'last_appearance', 'first_appearance_percentage_timeline']].head(20))

# %%
def create_log_heatmap(filtered_data, title):
    """
    Create an informative heatmap using the best combination of techniques.
    """

    #NOTE: the order of the labels on the y axis corresponds to the order of columns in filtered_data. So if you've filtered the columns with a sorted list the columns will appear in that sorted order
    
    # Apply log transformation and percentile clipping
    log_data = np.log1p(filtered_data)
    vmin = np.percentile(log_data.values, 5)
    vmax = np.percentile(log_data.values, 95)
    
    # Get data dimensions
    num_labels = filtered_data.shape[1]
    num_months = filtered_data.shape[0]
    
    # Direct cell size controls - these directly set the cell dimensions
    cell_width_inches = 0.3  # Exact width of each cell in inches
    cell_height_inches = 0.2  # Exact height of each cell in inches
    
    # Colorbar height control (fraction of the heatmap height)
    colorbar_height_fraction = 0.5  # Controls the height of the colorbar (0.0 to 1.0)
    
    # Calculate exact figure size based on cell dimensions
    # Add some padding for labels and colorbar
    padding_width = 4   # inches for y-labels and colorbar
    padding_height = 7  # inches for title and x-labels
    
    fig_width = (num_months * cell_width_inches) + padding_width
    fig_height = (num_labels * cell_height_inches) + padding_height
    
    # Create figure with exact dimensions
    fig, ax = plt.subplots(figsize=(fig_width, fig_height))
    
    # Create heatmap
    sns.heatmap(log_data.T, 
                cmap="YlOrRd", 
                linewidths=0.1,
                vmin=vmin,
                vmax=vmax,
                square=False,
                xticklabels=True,
                yticklabels=True,
                cbar_kws={'label': f'log(Count + 1)', 'shrink': colorbar_height_fraction},
                ax=ax)
    
    # Force exact aspect ratio to match our cell dimensions
    ax.set_aspect(cell_height_inches / cell_width_inches)
    
    plt.title(title)
    plt.ylabel("Label")
    plt.xlabel("Year-Month")
    plt.yticks(rotation=0)
    plt.xticks(rotation=90)
    plt.tight_layout()
    plt.show()

# %%
df_truth_label_counts_per_month = pd.read_parquet(path_analysis / 'df_truth_label_counts_per_month.parquet') 
df_truth_label_counts_per_month.head()

# %%
#### Test Code



def calc_label_level_label_freq_per_month(label_counts_per_month):
    """
    Calculate label-level frequencies as percentage of each label relative to all labels for each month.
    
    Parameters:
    - label_counts_per_month: DataFrame with shape (month x labels) containing counts
    - df: Not used in this implementation, kept for compatibility
    - time_col: Not used in this implementation, kept for compatibility
    
    Returns:
    - DataFrame with same shape as input but with percentages instead of counts
    """
    # Calculate row-wise percentages (each month sums to 100%)
    label_frequencies_per_month = label_counts_per_month.div(label_counts_per_month.sum(axis=1), axis=0) * 100
    
    return label_frequencies_per_month


result = calc_label_level_label_freq_per_month(df_truth_label_counts_per_month)
display(result.head(10))

# %%

#Filter Count per month per top volatility
TOP_N = 50

volatility = (df_truth_label_counts_per_month.max(axis=0) - df_truth_label_counts_per_month.min(axis=0)) / df_truth_label_counts_per_month.mean(axis=0)
sorted_selected_labels = volatility.sort_values(ascending=False).head(TOP_N).index
sorted_by = '- Sorted by Volatility'

min_volatility = volatility[sorted_selected_labels].min()
column_filtered_df_truth_label_counts_per_month = df_truth_label_counts_per_month[sorted_selected_labels]

assert len(sorted_selected_labels) == len(column_filtered_df_truth_label_counts_per_month.columns), f"Expected {len(sorted_selected_labels)} columns, but got {len(column_filtered_df_truth_label_counts_per_month.columns)}"


create_log_heatmap(column_filtered_df_truth_label_counts_per_month, 
                   title=f"Label Count Over Time - Top {TOP_N} Most Volatile Labels {sorted_by} - Min Volatility: {min_volatility:.2f} = (maxCount - minCount )/ MeanCount")

# %%

TOP_N = 50

# ONLY DISPLAY TOP_N VALUEs
total_label_level_frequency = df_truth_label_counts_per_month.sum(axis=0)

# Select top N labels by frequency
sorted_selected_labels = total_label_level_frequency.sort_values(ascending=False).head(TOP_N).index
sorted_by = '- Sorted by Frequency'

min_chart_level_frequency = total_label_level_frequency[sorted_selected_labels].min()
# min_volatility = volatility[selected_labels].min()
label_label_level_freq_per_month_top_n = df_truth_label_counts_per_month[sorted_selected_labels]


print("Total Count values for selected labels:")
# display(total_counts[selected_labels])


create_log_heatmap(label_label_level_freq_per_month_top_n, f"Label Count Over Time - Top {TOP_N} Most Chart-level Frequent Labels {sorted_by} - Min Count: {min_chart_level_frequency:.2f}")

# %%
df_truth_chart_level_label_freqs_per_month = pd.read_parquet(path_analysis / 'df_truth_chart_level_label_freqs_per_month.parquet') 
df_truth_chart_level_label_freqs_per_month.head()

# %%

TOP_N = 50

# ONLY DISPLAY TOP_N VALUEs
total_label_level_frequency = df_truth_chart_level_label_freqs_per_month.sum(axis=0)

# Select top N labels by frequency
sorted_selected_labels = total_label_level_frequency.sort_values(ascending=False).head(TOP_N).index
sorted_by = '- Sorted by Frequency'

min_chart_level_frequency = total_label_level_frequency[sorted_selected_labels].min()

label_label_level_freq_per_month_top_n = df_truth_chart_level_label_freqs_per_month[sorted_selected_labels]


print("Total Chartlevel frequency values for selected labels:")
# display(total_chart_level_frequency[selected_labels])


create_log_heatmap(label_label_level_freq_per_month_top_n, f"Label Chartlevel Frequency Over Time - Top {TOP_N} {sorted_by} - Min Chart level Freq: {min_chart_level_frequency:.3f}")

# %% [markdown]
# 

# %%


# %%
def plot_label_frequencies_per_month(label_freqs, title='Label Frequency Over Time',legend_filter_threshold=0.1, plot_width=15):
    """
    Plot all label frequencies over time, but only show in the legend those with at least one value > filter_threshold.
    The legend is sorted by descending average frequency across all months.
    """
    # Find labels with at least one frequency > filter_threshold
    labels_to_show = label_freqs.columns[(label_freqs > legend_filter_threshold).any(axis=0)]
    
    # Calculate height based on width (maintain aspect ratio)
    plot_height = plot_width * 0.4  # Height is 40% of width
    
    ax = label_freqs.plot(figsize=(plot_width, plot_height), legend=False)
    plt.title(title)
    plt.ylabel('Percentage of Charts with this label')
    plt.xlabel('Month')

    # Add legend only for selected labels
    handles, _ = ax.get_legend_handles_labels()
    handles_to_show = [h for h, l in zip(handles, label_freqs.columns) if l in labels_to_show]
    labels_to_show_list = [l for l in label_freqs.columns if l in labels_to_show]
    # Calculate average frequency across all months for labels in labels_to_show_list
    avg_freqs = label_freqs[labels_to_show_list].mean()

    # Create a list of labels sorted by descending average frequency
    labels_sorted_by_avg_freq = avg_freqs.sort_values(ascending=False).index.tolist()

    # Reorder handles_to_show to match the order in labels_sorted_by_avg_freq
    handles_dict = dict(zip(label_freqs.columns, handles))
    handles_to_show_sorted = [handles_dict[label] for label in labels_sorted_by_avg_freq if label in handles_dict]

    ax.legend(handles_to_show_sorted, labels_sorted_by_avg_freq, loc='upper right', bbox_to_anchor=(1.2, 1), title=f'Labels (max freq > {legend_filter_threshold})')

    plt.tight_layout()
    plt.grid(True, which='both', axis='both', linestyle='--', alpha=0.5)
    
    plt.show()
    return labels_sorted_by_avg_freq

# %%


# %% [markdown]
# ## Chart level Frequency Timeline

# %%
#TODO ALL of label support function + these 2 lines need to be moved to notebook
FREQUENCY_SPLIT = 0.1
# FREQUENCY_SPLIT = None


if FREQUENCY_SPLIT is not None:
    labels_above_threshold = df_truth_chart_level_label_freqs_per_month.columns[(df_truth_chart_level_label_freqs_per_month > FREQUENCY_SPLIT).any(axis=0)]
    labels_below_threshold = df_truth_chart_level_label_freqs_per_month.columns[(df_truth_chart_level_label_freqs_per_month <= FREQUENCY_SPLIT).all(axis=0)]

    df_labels_above_threshold = df_truth_chart_level_label_freqs_per_month[labels_above_threshold]
    df_labels_below_threshold = df_truth_chart_level_label_freqs_per_month[labels_below_threshold]

    labels_sorted_by_avg_freq = plot_label_frequencies_per_month(df_labels_above_threshold, title=f'Chart Level Frequency [0,1] Over Time > {FREQUENCY_SPLIT}%', legend_filter_threshold=0.1, plot_width=12)
    labels_sorted_by_avg_freq = plot_label_frequencies_per_month(df_labels_below_threshold, title=f'Chart Level Frequency [0,1] Over Time < {FREQUENCY_SPLIT}%', legend_filter_threshold=0.05, plot_width=12)
else:
    labels_sorted_by_avg_freq = plot_label_frequencies_per_month(df_truth_chart_level_label_freqs_per_month, legend_filter_threshold=0.1, plot_width=12)


# %%

# TODO refactor that function to make it generic and instead five it the cummulative freq calculated below in applied_details
def plot_cumulative_chart_level_freq_percentage_top_labels(label_freqs, top_n=10):
    """
    For each month, calculate the cumulative percentage of the top N labels.
    Plots the cumulative percentage over time.
    """
    # For each month/row, order frequencies in descending order, filter by the top N labels and sum their frequencies
    top_labels_per_month = label_freqs.apply(lambda row: row.sort_values(ascending=False).head(top_n).sum(), axis=1)
    print(type(top_labels_per_month))
    plt.figure(figsize=(15, 6))
    plt.plot(top_labels_per_month.index, top_labels_per_month.values, marker='o')
    plt.title(f'Cumulative Chart-Level Frequency Percentage of Top {top_n} Labels per Month')
    plt.ylabel('Cumulative Percentage')
    plt.xlabel('Month')
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.grid(True, which='both', axis='both', linestyle='--', alpha=0.5)
    plt.show()
    return top_labels_per_month

#TODO ALL of label support function + these 2 lines need to be moved to notebook
cumulative_top10 = plot_cumulative_chart_level_freq_percentage_top_labels(df_truth_chart_level_label_freqs_per_month, top_n=10)

# %%
copied_df_truth_chart_level_label_freqs_per_month = df_truth_chart_level_label_freqs_per_month.copy()

top_n = 10

# Get the sum of top_n labels for each month
applied_sum = copied_df_truth_chart_level_label_freqs_per_month.apply(lambda row: row.sort_values(ascending=False).head(top_n).sum(), axis=1)

# Get the top_n labels and their frequencies for each month
def get_top_labels_and_freqs(row, n):
    top_labels = row.sort_values(ascending=False).head(n)
    return {
        'labels': top_labels.index.tolist(),
        'frequencies': top_labels.values.tolist()
    }

applied_details = copied_df_truth_chart_level_label_freqs_per_month.apply(lambda row: get_top_labels_and_freqs(row, top_n), axis=1)

# Create DataFrame with separate columns for each top_n position
df_data = {'cumulative_frequency': applied_sum.values}

# Add columns for each top_n position
for i in range(top_n):
    label_col = f'top_{i+1}'
    freq_col = f'top_{i+1}_frequency'
    
    df_data[label_col] = [details['labels'][i] if i < len(details['labels']) else None 
                          for details in applied_details]
    df_data[freq_col] = [details['frequencies'][i] if i < len(details['frequencies']) else None 
                         for details in applied_details]

top_labels_df = pd.DataFrame(df_data, index=applied_details.index)

print(f"Sum of top {top_n} labels per month:")
print(f"\nTop {top_n} labels DataFrame with separate columns:")
display(top_labels_df.head())
print(f"\nExample - detailed view for first month ({top_labels_df.index[0]}):")
print(f"  Top 1: {top_labels_df.iloc[0]['top_1']} ({top_labels_df.iloc[0]['top_1_frequency']:.3f})")
print(f"  Top 2: {top_labels_df.iloc[0]['top_2']} ({top_labels_df.iloc[0]['top_2_frequency']:.3f})")
print(f"  Top 3: {top_labels_df.iloc[0]['top_3']} ({top_labels_df.iloc[0]['top_3_frequency']:.3f})")

# Store results
applied = applied_sum  # Keep backward compatibility
top_labels_details = applied_details
top_labels_dataframe = top_labels_df

# %% [markdown]
# ### Label Level Frequencies

# %%

df_truth_label_level_label_freqs_per_month = pd.read_parquet(path_analysis / 'df_truth_label_level_label_freqs_per_month.parquet') 


# %%


# print('percentage_timeline' in df_truth_label_counts_per_month.columns)
# df_truth_label_level_label_freqs_per_month = df_truth_label_counts_per_month.div(df_truth_label_counts_per_month.sum(axis=1), axis=0) * 100

TOP_N = 50

# ONLY DISPLAY TOP_N VALUEs
total_label_level_frequency = df_truth_label_level_label_freqs_per_month.sum(axis=0)

# Select top N labels by frequency
sorted_selected_labels = total_label_level_frequency.sort_values(ascending=False).head(TOP_N).index
sorted_by = '- Sorted by Frequency'

min_label_level_frequency = total_label_level_frequency[sorted_selected_labels].min()

label_label_level_freq_per_month_top_n = df_truth_label_level_label_freqs_per_month[sorted_selected_labels]

create_log_heatmap(label_label_level_freq_per_month_top_n, f"Label-level Label Frequency Over Time - Top {TOP_N} {sorted_by} - Min Label level Freq: {min_chart_level_frequency:.3f}")

# %%
labels_sorted_by_avg_label_level_freq = plot_label_frequencies_per_month(df_truth_label_level_label_freqs_per_month, legend_filter_threshold=0.1, plot_width=12)

# %%

df_top_labels_per_month = pd.read_parquet(path_analysis / 'df_top_labels_per_month.parquet') 
df_top_freqs_per_month = pd.read_parquet(path_analysis / 'df_top_freqs_per_month.parquet') 

specific_row = random.choice(df_top_labels_per_month.index.tolist())

# specific_row = '2025-11'
display(df_top_labels_per_month.loc[[specific_row]])
display(df_top_freqs_per_month.loc[[specific_row]])

# specific_row = '2025-11'
display(df_top_labels_per_month.loc[[specific_row]])
display(df_top_freqs_per_month.loc[[specific_row]])

print('Top 10 labels per month:')
display(df_top_labels_per_month.head(10))
print('Frequencies of top 10 labels per month:')
display(df_top_freqs_per_month.head(10))

# %%


# %%
def plot_label_value_histogram(label_value_df, column_to_plot, title, ylabel, color='C0', figsize=(15, 6), max_top_k_labels=120, min_value_threshold=None):
    """
    Plots a histogram of label percentages.
    """
    label_percentages_df_subset = label_value_df

    if min_value_threshold is not None:
        label_percentages_df_subset = label_percentages_df_subset[label_percentages_df_subset[column_to_plot].abs() > min_value_threshold]
        # Print in orange using ANSI escape codes
        print(f"{Fore.YELLOW}WARNING: Displaying only labels with {column_to_plot} greater than {min_value_threshold}{Style.RESET_ALL}")

    if max_top_k_labels and label_percentages_df_subset.shape[0] > max_top_k_labels:
        label_percentages_df_subset = label_percentages_df_subset[:max_top_k_labels]
        print(f"{Fore.YELLOW}WARNING: Displaying only the top {max_top_k_labels} {column_to_plot} labels{Style.RESET_ALL}")

    plt.figure(figsize=figsize)
    plt.bar(label_percentages_df_subset.index, label_percentages_df_subset[column_to_plot], color=color)  # Use a reddish color

    plot_title = title
    if min_value_threshold is not None:
        plot_title+= f' - Min Threshold: {min_value_threshold}'
    
    if max_top_k_labels is not None:
        plot_title+= f' - Max Top {max_top_k_labels} Labels'
    
    plt.title(plot_title)
    plt.ylabel(ylabel)
    plt.xlabel('Label')
    plt.xticks(rotation=90)
    plt.tight_layout()
    plt.grid(True, which='both', axis='both', linestyle='--', alpha=0.5)
    plt.show()


# %%
train_label_count_support_df = pd.read_parquet(path_analysis / 'df_train_label_count_support.parquet') 
plot_label_value_histogram(train_label_count_support_df, column_to_plot='Count', title='Train Label Count', ylabel='Label Count', min_value_threshold=2)

# %%
test_label_count_support_df = pd.read_parquet(path_analysis / 'df_test_label_count_support.parquet') 
plot_label_value_histogram(test_label_count_support_df, column_to_plot='Count', title='Test Label Count', ylabel='Label Count', min_value_threshold=2)

# %%
label_percentages_merged_sorted_by_percentage_diff = pd.read_parquet(path_analysis / 'label_percentages_merged_sorted_by_percentage_diff.parquet') 
plot_label_value_histogram(label_percentages_merged_sorted_by_percentage_diff, column_to_plot='Percentage_diff', title='Labels vs Percentage Difference (Train - Test)', ylabel='Percentage Difference', color='#d62728', min_value_threshold=0.1)

# %%
label_percentages_merged_sorted_by_train = pd.read_parquet(path_analysis / 'label_percentages_merged_sorted_by_train.parquet') 
plot_label_value_histogram(label_percentages_merged_sorted_by_train, column_to_plot='Percentage_train', title='Labels vs Percentage in Train Split', ylabel='Percentage of Total Labels', min_value_threshold=0.1)
plot_label_value_histogram(label_percentages_merged_sorted_by_train, column_to_plot='Percentage_test', title='Labels vs Percentage in Test Split', ylabel='Percentage of Total Labels', min_value_threshold=0.01)

# %%
with open(path_analysis / 'label_missing_in_train_or_test.pkl', 'rb') as f:
    counts_labels_in_test_not_in_train_df, counts_labels_in_train_not_in_test_df  = pickle.load(f)

display(counts_labels_in_test_not_in_train_df.head(10))
display(counts_labels_in_train_not_in_test_df.head(10))

# %%


# %%


# %%
# In practice, values above 1 suggest a noticeable shift, which could impact model generalization. 
# You may want to inspect which labels contribute most to the divergence and consider mitigation strategies if this shift is problematic.
with open(path_analysis / 'result_kl_div_distance.pkl', 'rb') as f:
    kl_div = pickle.load(f)
print(f"KL divergence (test || train): {kl_div}")

# %%
# Jaccard distance = 1 - Jaccard similarity
# Jaccard similarity = |A ∩ B| / |A ∪ B|

# Jaccard distance (0 = identical sets, 1 = completely different sets)
with open(path_analysis / 'result_jaccard_distance.pkl', 'rb') as f:
    jaccard_dist = pickle.load(f)
print(f"Jaccard distance between test and train: {jaccard_dist}")

# %%

if not (path_analysis / 'result_chi_results.pkl').exists():
    print("Chi-squared results file does not exist. Skipping statistical significance test.")
else:
    with open(path_analysis / 'result_chi_results.pkl', 'rb') as f:
        chi2, p, degrees_of_freedom, expected  = pickle.load(f)

    P_THRESHOLD = 0.05
    if p < P_THRESHOLD:
        print(f"The difference between train and test splits is statistically significant (p < {P_THRESHOLD}).")
    else:
        print(f"The difference between train and test splits is NOT statistically significant (p >= {P_THRESHOLD}).")

    print(f"Chi-squared statistic: p-value: {p}, Chi2: {chi2}, Degrees of Freedom: {degrees_of_freedom}")

# %%
total_analysis_time = time.time() - analysis_start_time

print(f"Finished Running analysis - Total time: {total_analysis_time:.2f} seconds ({total_analysis_time/60:.2f} minutes)")

# %%

# %%
import pandas as pd

evidence = pd.read_csv("s3://climl-us-bucket/Optum_Health_Data_Assets/V3/v3_00_DE/assets/dedup/eval/suki975_CM_Local_and_SukiCodes_in_text.csv")

# %%
evidence.columns

# %%
evidence

# %%
from ast import literal_eval

evidence["Suki_Codes"] = evidence["Suki_Codes"].apply(literal_eval)
evidence["Perf_CM_outputs_with_suki_codes_in_text"] = evidence["Perf_CM_outputs_with_suki_codes_in_text"].apply(literal_eval)
evidence["Local_run_CM"] = evidence["Local_run_CM"].apply(literal_eval)

# %%
import pandas as pd

# Assuming evidence is your DataFrame
def compare_codes(evidence: pd.DataFrame) -> pd.DataFrame:
    # Ensure lists are properly handled
    def safe_len(x):
        return len(x) if isinstance(x, list) else 0

    def match_lists(list1, list2):
        if isinstance(list1, list) and isinstance(list2, list):
            return set(list1) == set(list2)  # Exact match ignoring order
        return False

    # Create comparison and counts
    evidence["Match_Suki_Perf"] = evidence.apply(
        lambda row: match_lists(row["Suki_Codes"], row["Perf_CM_outputs_with_suki_codes_in_text"]), axis=1
    )

    evidence["Count_Suki_Codes"] = evidence["Suki_Codes"].apply(safe_len)
    evidence["Count_Perf_CM"] = evidence["Perf_CM_outputs_with_suki_codes_in_text"].apply(safe_len)
    evidence["Count_Local_CM"] = evidence["Local_run_CM"].apply(safe_len)

    return evidence

# Example usage:
evidence = compare_codes(evidence)
# print(evidence.head())

# %%
evidence

# %%
# Calculate True/False counts
true_count = evidence["Match_Suki_Perf"].sum()  # True values
false_count = len(evidence) - true_count
total = len(evidence)

# Percentage
true_pct = (true_count / total) * 100

print(f"Total rows: {total}")
print(f"True matches: {true_count}")
print(f"False matches: {false_count}")
print(f"True match percentage: {true_pct:.2f}%")

# Optional: Average counts for each list column
avg_suki = evidence["Count_Suki_Codes"].mean()
avg_perf = evidence["Count_Perf_CM"].mean()
avg_local = evidence["Count_Local_CM"].mean()

print(f"Average Suki codes per row: {avg_suki:.2f}")
print(f"Average Perf CM codes per row: {avg_perf:.2f}")
print(f"Average Local CM codes per row: {avg_local:.2f}")

# %%
import pandas as pd

def compute_code_differences(evidence: pd.DataFrame) -> pd.DataFrame:
    def safe_set(x):
        return set(x) if isinstance(x, list) else set()

    intersections = []
    suki_not_in_perf = []
    perf_not_in_suki = []
    perf_not_in_local = []
    extra_perf_counts = []

    for _, row in evidence.iterrows():
        suki = safe_set(row["Suki_Codes"])
        perf = safe_set(row["Perf_CM_outputs_with_suki_codes_in_text"])
        local = safe_set(row["Local_run_CM"])

        # Intersection between Suki and Perf
        inter = suki & perf

        # Differences
        suki_diff = suki - perf
        perf_diff = perf - suki
        perf_local_diff = perf - local  # Perf codes not in Local

        intersections.append(len(inter))
        suki_not_in_perf.append(list(suki_diff))
        perf_not_in_suki.append(list(perf_diff))
        perf_not_in_local.append(list(perf_local_diff))
        extra_perf_counts.append(len(perf_local_diff))

    # Add new columns
    evidence["Intersection_Suki_Perf"] = intersections
    evidence["Suki_Not_in_Perf"] = suki_not_in_perf
    evidence["Perf_Not_in_Suki"] = perf_not_in_suki
    evidence["Perf_Not_in_Local"] = perf_not_in_local
    evidence["Extra_Perf_Count"] = extra_perf_counts

    return evidence




# %%
evidence = compute_code_differences(evidence)

# %%
evidence

# %%
def compute_metrics(evidence: pd.DataFrame) -> pd.DataFrame:
    def safe_len(x): return len(x) if isinstance(x, list) else 0

    evidence["Extra_Suki"] = evidence["Suki_Not_in_Perf"].apply(safe_len)
    evidence["Extra_Perf"] = evidence["Perf_Not_in_Suki"].apply(safe_len)

    evidence["Suki_Coverage"] = evidence.apply(
        lambda row: row["Intersection_Suki_Perf"] / safe_len(row["Suki_Codes"]) if safe_len(row["Suki_Codes"]) > 0 else 0,
        axis=1
    )
    evidence["Perf_Coverage"] = evidence.apply(
        lambda row: row["Intersection_Suki_Perf"] / safe_len(row["Perf_CM_outputs_with_suki_codes_in_text"]) if safe_len(row["Perf_CM_outputs_with_suki_codes_in_text"]) > 0 else 0,
        axis=1
    )

    return evidence

# Aggregate summary
def summarize_metrics(evidence: pd.DataFrame):
    evidence = compute_metrics(evidence)
    total_cases = len(evidence)
    total_intersection = evidence["Intersection_Suki_Perf"].sum()
    total_extra_suki = evidence["Extra_Suki"].sum()
    total_extra_perf = evidence["Extra_Perf"].sum()
    avg_suki_cov = evidence["Suki_Coverage"].mean()
    avg_perf_cov = evidence["Perf_Coverage"].mean()

    print(f"Total cases: {total_cases}")
    print(f"Total intersection codes: {total_intersection}")
    print(f"Total extra Suki codes: {total_extra_suki}")
    print(f"Total extra Perf codes: {total_extra_perf}")
    print(f"Average Suki coverage: {avg_suki_cov:.2f}")
    print(f"Average Perf coverage: {avg_perf_cov:.2f}")

# %%
summarize_metrics(evidence=evidence)

# %% [markdown]
# UNIQUE SUKI CODES

# %%
def get_global_suki_unique_and_missing(evidence: pd.DataFrame):
    # Flatten all Suki codes and Perf codes into sets
    all_suki_codes = set(code for codes in evidence["Suki_Codes"] if isinstance(codes, list) for code in codes)
    all_perf_codes = set(code for codes in evidence["Perf_CM_outputs_with_suki_codes_in_text"] if isinstance(codes, list) for code in codes)

    # Unique Suki codes
    unique_suki_codes = sorted(all_suki_codes)

    # Suki codes not in Perf
    suki_not_in_perf = sorted(all_suki_codes - all_perf_codes)

    # Counts
    total_suki = len(unique_suki_codes)
    missing_count = len(suki_not_in_perf)
    missing_pct = (missing_count / total_suki * 100) if total_suki > 0 else 0

    return {
        "Unique_Suki_Codes": unique_suki_codes,
        "Total_Unique_Suki_Codes": total_suki,
        "Suki_Not_in_Perf": suki_not_in_perf,
        "Count_Suki_Not_in_Perf": missing_count,
        "Percentage_Suki_Not_in_Perf": round(missing_pct, 2)
    }


# Example usage:
result = get_global_suki_unique_and_missing(evidence)
print("Unique Suki Codes:", result["Unique_Suki_Codes"])
print("Total Suki Codes:", result["Total_Unique_Suki_Codes"])
print("Suki Codes Not in Perf:", result["Suki_Not_in_Perf"])
print("Count Missing:", result["Count_Suki_Not_in_Perf"])
print("Percentage of Suki codes not in Perf:", result["Percentage_Suki_Not_in_Perf"], "%")

# %% [markdown]
# Malformed codes present in SUKI: 'B0.29', 'B0.78', 'B0.79'..

# %%
import re

def find_invalid_icd10_codes(codes):
    """
    Check ICD-10-CM codes against the format:
    - Starts with a letter
    - Followed by at least 2 digits
    - Optional: decimal point and up to 4 alphanumeric characters
    """
    pattern = r'^[A-Z][0-9]{2}(\.[A-Z0-9]{1,4})?$'
    invalid_codes = [code for code in codes if not re.match(pattern, code)]
    return invalid_codes

# Example usage:
codes = ['A0.84', 'A69.20', 'B0.01', 'B0.09', 'B0.29', 'B0.78', 'B0.79',
         'B20', 'B3.49', 'B3.51', 'B3.54', 'B3.72', 'B3.79', 'B37.83',
         'B9.58', 'B9.77', 'C0.69', 'C1.82', 'C1.87']

invalid = find_invalid_icd10_codes(result["Unique_Suki_Codes"])
print("Invalid ICD-10-CM codes:",invalid)

evidence.loc[evidence['Perf_CM_outputs_with_suki_codes_in_text'].apply(lambda x: 'Z23' in x),['Suki_Codes', 'Suki_Descriptions', 'Perf_CM_outputs_with_suki_codes_in_text']]
# TODO check indices where Z23 was unmatched if we were predicting this

# %%
print("Percentage of Suki codes not in Perf which are malformed:",100*len(set(invalid)&set(result["Suki_Not_in_Perf"])) / (result["Count_Suki_Not_in_Perf"]))

# %% [markdown]
# SUKI descriptions influencing Perf Runs
# - Average code count has increased from 2.92 in Local Run to 3.57 in Perf run (at par with Suki Average: 3.5)

# %%
evidence.columns

# %%
evidence_extra_perf_count = evidence[evidence["Extra_Perf_Count"] > 0]

# %% [markdown]
# The SUKI descriptions in the text are influencing the model to predict more codes than usual.

# %%
evidence_extra_perf_count[["mapped_doc_id","Local_run_CM","Suki_Codes","Suki_Descriptions","Perf_CM_outputs_with_suki_codes_in_text",'Perf_Not_in_Local']]

# %%


# %%





