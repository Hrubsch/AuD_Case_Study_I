from database_connector import database_connector

def find_devices() -> list:
    """Find all devices in the database."""
    db_connector = database_connector.get_table('devices')
    # Search the database for all devices that are active
    result = db_connector.all()
    
    # The result is a list of dictionaries, we only want the device names
    if result:
        result = [x["device_name"] for x in result]
    
    return result

if __name__ == "__main__":
    print(find_devices())