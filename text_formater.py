def text_formater(volume):
    with open("scraped_volume" + volume + ".txt", 'r', encoding='utf-8') as file:
        # Initialize an empty list to hold processed lines
        processed_lines = []
        newline_count = 0
        entry_index_on_page = 0

        # Loop through each line, checking if it's empty or not
        for line in file.readlines():
            if line.strip():  # If the line is not empty (ignoring whitespace)
                # Add the non-empty line to the list, ensuring it ends with a space for proper joining
                if newline_count > 1 and line.startswith("entry:"):

                    processed_lines.append('\n' + line)
                else:
                    processed_lines.append(line)
                newline_count = 0
            else:  # If the line is empty, it indicates a paragraph break
                newline_count += 1

        # Join the processed lines, adding a space between lines that are part of the same paragraph
        processed_text = ' '.join(processed_lines)

        with open("scraped_formated_volume"  + volume + ".txt", 'w', encoding='utf-8') as output_file:
            output_file.write(processed_text)

        #print(processed_text)