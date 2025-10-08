# main.py

import pandas as pd
from asset_calculation import asset_calculation
from transaction_calculation import group_transactions_by_category

excel_file_path = 'all-a-and-h (4).xlsx'
additional_cash_value = 26774  # From Spreadsheet, Net Worth -> DayToDay Cash
crypto_value = 4921  # From Spreadsheet
print_alpha = True

asset_types = {
    'Market': ['SPLG', 'PREIX', 'FZROX', 'FXAIX', 'VOO'],
    'Value': ['SCHD', 'DODGX', 'FLCOX', 'FSPGX', 'FISVX', 'DGRO', 'DIVO', 'FDVV'],
    'Growth': ['VGT', 'SCHG', 'QQQM', 'FSPGX'],
    'RSU': ['ORCL'],
    'Cash': ['Cash', 'TFLO', 'SGOV', 'PAAA', 'JAAA', 'TBUX'],
    'Income': ['JEPQ', 'SPYI', 'JEPI', 'FEPI', 'QQQI', 'GPIX', 'GPIQ', 'QDTE', 'VBIL','GSST', 'GLDM', 'BTCI', 'IBIT'],
    'International': ['VYMI', 'AVDV', 'IDVO', 'VXUS'],
    'Equity': [ 'O', 'VICI', 'PFE', 'MRK', 'LUV', 'CRM',
               'ARCC', 'CSWC', 'ELV', 'CCL', 'LMT', 'MDLZ', 'PEP',  'NEE', 'LRCX', 'FICO',
                'PFE', 'CAT', 'HTGC', 'TROW', 'MAIN', 'SPGI', 'AMT', 'UNH', 'BR',
               'OTIS', 'MCD', 'ADBE', 'GOOGL', 'BRK.B', 'PLD', 'WDAY', 'AMZN', 'BALL'],
    'SmallCap': ['AVUV', 'VBR'],
    'Target': ['VTTHX', 'TRRJX'],
    'Alpha': [],
    'Alternative': ['CRYPTO']
}

# Hard-coded list for categorizing Debits with dollar amounts
debit_category_map = {
    # 'House': {'Descriptions': ['House Cleaning'], 'Amounts': [300]},
    'Kids': {'Descriptions': ['Allowance'], 'Amounts': [60]},
    'Auto Insurance': {'Descriptions': ['Auto Insurance'], 'Amounts': [225]},
    'Health Care': {'Descriptions': ['Health Insurance'], 'Amounts': [440]},
    'Life Insurance': {'Descriptions': ['Life Insurance'], 'Amounts': [303]},
  #  'Travel': {'Descriptions': ['Safari'], 'Amount': 1063},
    'Auto Payment': {'Descriptions': ['Auto Payment'], 'Amounts': [500]},
    # 'Earnings': {'Descriptions': ['Earnings'], 'Amounts': [1018]},
    # 'Reimbursement': {'Descriptions': ['Deposit Reimbursement'], 'Amounts': [-736.57]},
}

# Create a map for category replacements
category_map = {
    'Earnings': {'Description': ['Oracle Corp', 'Denver', 'CREDIT-CASH BACK', 'Oracle']},
    'Grocery': {'Description': ['SPROUTS', 'TRADER JOE', 'SAFEWAY', 'MARCZYK', 'KING SOOPER', 'NATURAL GROCERS', 'Royal Crest', 'WHOLE FOODS', 'Bimbo', 'WHOLEFDS', 'CITY-MARKET','CLARK','FORTE FRUITS', 'MONROE ORGANIC FARMS']},
    'Alarm/TV/Internet/Cell': {'Category': ['Internet', 'Phone/Cable'], 'Description': ['APPLE', 'MCAFEE', 'Amazon web']},
    'Travel': {'Category': ['Other Travel', 'Lodging', 'Airfare','Car Rental'], 'Description': ['RAOCOPARKS', 'Travel Guard', 'SPYMUSEUM', 'DENVER AIRPORT', 'ECITIZEN','UKVI','GOLDFINCH LTD']},
    'Clothing': {'Description': ['NORDSTROM', 'MACY', 'BANANA REPUBLIC', 'OLD NAVY', 'J CREW', 'LOFT', 'GAP', 'H&M', 'ZARA', 'UNIQLO', 'NIKE', 'ADIDAS', 'LULULEMON', 'PATAGONIA', 'REI', 'COLUMBIA', 'ARC\'TERYX', 'MARMOT', 'OUTDOOR RESEARCH', 'SMARTWOOL', 'ICEBREAKER', 'BUFF', 'BUFFALO EXCHANGE', 'PLATO\'S CLOSET', 'GOODWILL', 'ARC', 'REI', 'COLUMBIA', 'ARC\'TERYX', 'MARMOT', 'OUTDOOR RESEARCH', 'SMARTWOOL', 'ICEBREAKER', 'BUFF', 'BUFFALO EXCHANGE', 'PLATO\'S CLOSET', 'GOODWILL', 'ARC', 'DSW', 'ROSS', 'UNTUCKED', 'TJ MAXX', 'MARSHALLS', 'BURLINGTON COAT FACTORY', 'KOHLS', 'TARGET', 'WALMART', 'COSTCO', 'SAM\'S CLUB', 'UNTUCKED', 'TJ MAXX', 'MARSHALLS', 'BURLINGTON COAT FACTORY', 'KOHLS', 'TARGET', 'WALMART', 'COSTCO', 'SAM\'S CLUB', 'UNTUCKit','FLEET FEET']},
    'House': {'Category': ['Bills & Utilities', 'Bill Payment'], 'Description': ['HOME DEPOT', 'LOWES', 'CITYOFDENVER', 'Ace on the fax', 'Denver Water Tracer', 'ACE HARDWAR', 'CITY FLORAL', 'ACE OF DENVER', 'DENVER TRUE VALUE', 'CENTRALHEAT CENTR', '99 ROOTER', 'FERGUSON','Denver Water','STAPLES']},
    'Kids': {'Description': ['DPS-TELLER', 'DENVERPARKS', 'SPEEDCUBE', 'YMCA OF DENVER', 'TELLER ELEM', 'DORIAN STUDIO', 'DENVER AREA COUNCIL', 'DENVER PUBLIC SCHOOLS', 'SWIM DOGS', 'CUBICLE', 'Denver Parks', 'LITTLE FEET', 'CHUCK&DONS','GREATER COLORADO COUN','SCOUTING','TELLER','LEGO','THE WIZARD','USA SWIMMING']},
    'Donation': {'Description': ['CHILDREN INCORPORATED', 'GoFundMe', 'Mighty Millions']},
    'Consumer Staples': {'Description': ['TARGET', 'WALMART', 'AVEDA INSTITUTE DENVER','CLEANERS LAUNDRY','WM SUPERCENTER']},
    'Entertainment': {'Description': ['FRISCONORDIC', 'Colorado Symphony', 'SEAT ENGINE', 'COMEDY UNDERG', 'AXS.COM']},
    'Consumer Discretionary': {'Category': ['Fees & Charges'], 'Description': ['Dicks', 'LAMPS PLUS', 'SHUTTERFLY', 'SNAPFISH', 'Dollar Tree', 'Barnes & Noble', 'FINBOX-STARTER', 'MORNINGSTAR', 'WILLIAMS-SONOMA', 'BREEZE', 'Amazon.com', 'Google One', 'DENVER BICYCLE', 'Sarah Lombardo','DPS-EXTENDED LEARNING','COURSERA','AMAZON','CERAMICS IN THE CITY','POTTERYBARN','MIKES BIKES','MICHAELS STORES']},
    'Dining': {'Description': ['DAILY GRIND', 'GRAND HYATT','HOPDODDY','WH Smith']},
    'Checks': {'Description': ['Draft']},
    'Gas/Automotive': {'Category': ['Auto & Transport'], 'Description': ['CO MOTOR VEHICLE', 'AIR CARE', 'DENVER ARTS COMPLEX GA', 'BIG O TIRES']},
    'Kids College': {'Category': ['Investments']},
    'Pet': {'Description': ['PETSMART', 'PETCO', 'CAMP BOW WOW', 'BLUE-9 PET']},
    'Sin': {'Description': ['Mayfair liquors', 'Stargazer', 'DUNKINDONUTS', 'OHFUDGESWEETNUT','JOY WINE AND SPIRITS']},
    'Ignore': {'Category': ['Transfer', 'INCOME', 'Payment/Credit', 'Uncategorized',  'Financial', 'Insurance'], 'Description': ['Check Deposit']},
    'Business': {'Description': ['DROPBOX', 'ZILLOW']},
    'Gift': {'Description': ['ENSTROM','REDBUBBLE','ON THE FLY']},
    'Reimbursement': {'Description': ['Deposit Reimbursement']},
}

def main():
    # Asset Calculation Section
    # Skip Calculation Section
    sorted_accumulated_market_values = asset_calculation(excel_file_path, additional_cash_value, crypto_value,
                                                          asset_types, print_alpha=print_alpha)
    #
    print(sorted_accumulated_market_values)
    print(sorted_accumulated_market_values['Market Value'].to_string(index=False))
    print(sorted_accumulated_market_values[['Asset Type']].to_string(index=False))
    print(sorted_accumulated_market_values[['Percentage']].to_string(index=False))
    #
    total_market_value = sorted_accumulated_market_values['Market Value'].sum()
    print(f"Total Market Value: {total_market_value}")

    # Expenses Section
    # Example usage
    #csv_file_paths = ['2025-09-16_transaction_download.csv',  '2025-09-16_transaction_download (1).csv', 'transactions (4).csv']
    #business_descriptions = [] # ['IN *ALPHA RESTORATION', 'CO SECRETARY STATE FEE', 'TURBOTAX']
    #group_transactions_by_category(csv_file_paths, business_descriptions, debit_category_map, category_map, print_transactions=True)

if __name__ == '__main__':
    main()