# asset_calculation.py

import pandas as pd

def extract_stock_data(excel_file_path):
    df = pd.read_excel(excel_file_path)
    extracted_df = df.iloc[:, [0, 4]].copy()
    extracted_df.columns = ['Stock Symbol', 'Market Value']
    extracted_df.loc[extracted_df['Stock Symbol'].isna(), 'Stock Symbol'] = 'Cash'
    extracted_df = extracted_df.dropna(subset=['Market Value'])
    return extracted_df

def create_lookup_table_v2(df, asset_type_map):
    lookup_table = df['Stock Symbol'].map(asset_type_map).fillna('Alpha')
    return lookup_table

def accumulate_market_value(df, asset_type_dict, print_alpha=False):
    df['Asset Type'] = df['Stock Symbol'].map(asset_type_dict).fillna('Alpha')

    if print_alpha:
        # Print all rows with 'Asset Type' equal to 'Alpha'
        alpha_rows = df[df['Asset Type'] == 'Alpha']
        print("Rows with 'Asset Type' equal to 'Alpha':")
        print(alpha_rows.sort_values(by='Market Value', ascending=False))


    target_df = df[df['Asset Type'] == 'Target'].copy()
    target_df['Market Value'] *= 0.79
    target_df['Asset Type'] = 'Market'

    cash_df = df[df['Asset Type'] == 'Target'].copy()
    cash_df['Market Value'] *= 0.21
    cash_df['Asset Type'] = 'Cash'

    df = pd.concat([df[df['Asset Type'] != 'Target'], target_df, cash_df])

    accumulated_values = df.groupby('Asset Type')['Market Value'].sum().reset_index()
    return accumulated_values

def sort_and_calculate_percentage(df):
    df = df.sort_values(by='Market Value', ascending=False)
    total_market_value = df['Market Value'].sum()
    df['Percentage'] = (df['Market Value'] / total_market_value) * 100
    return df

def asset_calculation(excel_file_path, additional_cash_value, crypto_value, asset_types, print_alpha=False):
    stock_data_df = extract_stock_data(excel_file_path)
    asset_type_dict = {symbol: asset_type for asset_type, symbols in asset_types.items() for symbol in symbols}
    stock_data_df['Asset Type'] = create_lookup_table_v2(stock_data_df, asset_type_dict)
    accumulated_market_values = accumulate_market_value(stock_data_df, asset_type_dict, print_alpha)

    crypto_row = pd.DataFrame([{'Asset Type': 'CRYPTO', 'Market Value': crypto_value}])
    accumulated_market_values = pd.concat([accumulated_market_values, crypto_row], ignore_index=True)

    cash_row = pd.DataFrame([{'Asset Type': 'Cash', 'Market Value': additional_cash_value}])
    accumulated_market_values = pd.concat([accumulated_market_values, cash_row], ignore_index=True)

    accumulated_market_values = accumulated_market_values.groupby('Asset Type')['Market Value'].sum().reset_index()
    sorted_accumulated_market_values = sort_and_calculate_percentage(accumulated_market_values)

    order = ['Market', 'Value', 'Growth', 'RSU', 'Cash', 'Income', 'International', 'Equity', 'SmallCap', 'Alpha', 'CRYPTO']
    sorted_accumulated_market_values = sorted_accumulated_market_values.set_index('Asset Type').reindex(order).reset_index()

    sorted_accumulated_market_values['Percentage'] = sorted_accumulated_market_values['Percentage'].map('{:.2f}%'.format)

    return sorted_accumulated_market_values