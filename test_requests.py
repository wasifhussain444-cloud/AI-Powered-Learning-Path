import requests

def main():
    url = "https://jsonplaceholder.typicode.com/todos/1"
    print(f"Fetching data from {url}...\n")
    
    try:
        response = requests.get(url)
        # Raise an exception for bad status codes
        response.raise_for_status()
        
        data = response.json()
        print("Success! Here is the data:")
        for key, value in data.items():
            print(f"  {key}: {value}")
        
    except requests.exceptions.RequestException as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    main()
