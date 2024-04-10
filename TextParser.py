with open("html.txt", 'r', encoding='utf-8') as file:
    # Initialize an empty list to hold processed lines
    processed_lines = []

    # Loop through each line, checking if it's empty or not
    for line in file.readlines():
        if line.strip():  # If the line is not empty (ignoring whitespace)
            # Add the non-empty line to the list, ensuring it ends with a space for proper joining
            processed_lines.append(line)
        else:  # If the line is empty, it indicates a paragraph break
            # Ensure the last non-empty line ends with a newline character to preserve paragraph breaks
            processed_lines[-1] = processed_lines[-1] + '\n'

    # Join the processed lines, adding a space between lines that are part of the same paragraph
    processed_text = ' '.join(processed_lines)

    print(processed_text)