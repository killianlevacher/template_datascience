



# Counts total for each value in a column, eg in column split there's 3 A's 4 B's etc
print(splits_concat['split'].value_counts())


sub = sub.dropna(subset=["Category"])

sub["Category"] = pd.Categorical(sub["Category"], categories=custom_order, ordered=True)

sub = sub.sort_values("Category")


code_counts = pd.read_csv(config[code_type]["code_counts"])
pred_df = pd.read_parquet(path_output / parquet_file)
cpt_results = pd.read_pickle(config[code_type]["fusion_predictions"])




results = []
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



pred_df = pd.merge(pred_df, df_epic_ehr, on='DocID', how='inner')


agg = (
            tmp.groupby("doc_idx")
            .agg(pred_labels = ("label",list))
            .reindex(range(pred.shape[0]),fill_value=[])

        )

sub_list = pred_df[column_category].unique()


code_counts['CumulativePercentage'] = code_counts['Percentage'].cumsum()  


df_epic_ehr_wa.columns


df_epic_ehr = pd.concat([df_epic_ehr_east_west, df_epic_ehr_wa], ignore_index=True)




def my_function(value):
  #  do something with each value
code_counts['Percentile'] = code_counts['CumulativePercentage'].apply(my_function) 

### Dealing with Nan values
# Only process values that are not Nan
mask = df["column_name"].notna()

# Convert PAT_ZIP to string and remove '.0' if present
  # Padding ZIP codes to 5 digits
df.loc[mask, column_name] = (
    df.loc[mask, column_name]
    .astype(str)
    .str.replace('.0', '', regex=False)
    .str.zfill(5)
)

 
code_counts = code_counts.sort_values("Count",ascending = False)


####################### ANALYSING DATA


# checking how many floats, str etc there is in each column
df['column_name'].apply(type).value_counts()


####################### MANIPULATING DATA

df["codes"] = df["Final_CPT"].apply(
                 lambda x: ast.literal_eval(x) if isinstance(x, str) else x)



#You get a new DataFrame train_dfthat:
# train_idx is an array of indexes [5, 7, 11, etc]
# Contains only the rows indexed by train_idx
# Has a new column "split"with the value 'train'for all rows
train_df = df.iloc[train_idx].assign(split='train')
                 

####################### ACCESSING ROWS AND COLUMNS

new_df = original_df[:5]  # First 5 rows
new_df = original_df.iloc[[0, 2, 4]]  # Specific rows by index


####################### ORGANIZING DATA

df_zip_to_svi = df_zip_to_svi.rename(columns={'zipcode': 'PAT_ZIP'})





