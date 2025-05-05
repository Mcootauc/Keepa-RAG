import os
import csv
import glob

def combine_first_5_lines():
    # Get all CSV files in the current directory
    csv_files = glob.glob('./*.csv')
    
    if not csv_files:
        print("No CSV files found in the current directory.")
        return
    
    # Create the output file
    with open('./combined.csv', 'w', newline='') as outfile:
        writer = None
        
        # Process each CSV file
        for i, file in enumerate(csv_files):
            print(f"Processing {file}...")
            
            with open(file, 'r', newline='') as infile:
                reader = csv.reader(infile)
                
                # Get the header from the first file
                if i == 0:
                    header = next(reader)
                    writer = csv.writer(outfile)
                    writer.writerow(header)
                else:
                    # Skip the header for subsequent files
                    next(reader)
                
                # Write the first 5 data rows
                for _ in range(5):
                    try:
                        row = next(reader)
                        writer.writerow(row)
                    except StopIteration:
                        # File has fewer than 5 data rows
                        break
    
    print(f"Combined data written to combined.csv")

if __name__ == "__main__":
    combine_first_5_lines()