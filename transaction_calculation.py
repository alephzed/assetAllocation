import pandas as pd



def group_transactions_by_category(csv_file_paths, business_descriptions, debit_category_map, category_map, print_transactions=False):
    # Read and concatenate all CSV files
    df_list = [pd.read_csv(file_path) for file_path in csv_file_paths]
    df = pd.concat(df_list, ignore_index=True)

    # Create a DataFrame for hard-coded transactions
    hard_coded_transactions = []
    for category, data in debit_category_map.items():
        for description in data['Descriptions']:
            for amount in data['Amounts']:  # Iterate over multiple amounts
                hard_coded_transactions.append({
                    'Description': description,
                    'Debit': amount,
                    'Credit': 0,
                    'Total': amount,
                    'Category': category,
                    'IsBusiness': False
                })
    hard_coded_df = pd.DataFrame(hard_coded_transactions)

    # Append hard-coded transactions to the main DataFrame
    df = pd.concat([df, hard_coded_df], ignore_index=True)

    # Check if 'Credit/debit indicator' column exists and treat Amount as Debit or Credit accordingly
    df['Debit'] = df.apply(lambda row: row['Debit'] if pd.notna(row['Debit']) else (row['Amount'] if row['Credit/debit indicator'] == 'Debit' else 0), axis=1)
    df['Credit'] = df.apply(lambda row: row['Credit'] if pd.notna(row['Credit']) else (row['Amount'] if row['Credit/debit indicator'] == 'Credit' else 0), axis=1)
    df['Total'] = df['Debit'] - df['Credit']

    # Mark business transactions by matching part of the description
    df['IsBusiness'] = df['Description'].apply(lambda x: any(business_desc in x for business_desc in business_descriptions))

    # Ignore rows where Category is in the 'Ignore' list
    ignore_categories = category_map.get('Ignore', {}).get('Category', [])
    df = df[~df['Category'].isin(ignore_categories)]

    # Update categories based on the map
    for category, criteria in category_map.items():
        if 'Description' in criteria:
            pattern = '|'.join(criteria['Description'])
            df.loc[df['Description'].str.contains(pattern, case=False, na=False), 'Category'] = category
        if 'Category' in criteria:
            df['Category'] = df['Category'].replace(criteria['Category'], category)

    # Ensure Earnings category values only come from the Credit category
    df.loc[(df['Category'] == 'Earnings') & (df['Credit'] == 0), 'Category'] = 'Uncategorized'

    # Handle the Earnings category separately after all other categories have been evaluated
    earnings_pattern = '|'.join(category_map.get('Earnings', {}).get('Description', []))
    df.loc[(df['Category'] == 'Uncategorized') & (df['Description'].str.contains(earnings_pattern, case=False, na=False)) & (df['Credit'] > 0), 'Category'] = 'Earnings'

    # Filter out business transactions
    df = df[~df['IsBusiness']]

    # Print transactions for each category if the flag is set
    if print_transactions:
        for category in df['Category'].unique():
            category_df = df[df['Category'] == category]
            print(f"Transactions for category '{category}':")
            print(category_df[['Description', 'Credit', 'Debit', 'Category']])

    # Print transactions in 'Other Services' and 'Merchandise' as "Unclassified"
    unclassified_df = df[df['Category'].isin(['Other Services', 'Merchandise', 'Other', 'Uncategorized', 'Income', 'Payment/Credit'])]
    print("Unclassified Transactions:")
    print(unclassified_df[['Description', 'Credit', 'Debit', 'Category']])

    # Group by 'Category' and sum 'Total' amounts
    grouped_df = df.groupby('Category')['Total'].sum().reset_index()

    # Filter out Payment/Credit and Earnings transactions
    filtered_df = df[(df['Category'] != 'Payment/Credit') & (df['Category'] != 'Earnings') & (df['Category'] != 'Ignore')  & (df['Category'] != 'Taxes')]
    # Print the grouped values per category
    print(grouped_df)

    total_excluding_payment_credit = filtered_df['Total'].sum()
    print(f"Total excluding Payment/Credit: {total_excluding_payment_credit}")