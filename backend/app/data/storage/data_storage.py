"""
Data Storage - Handles storage and retrieval of processed data
"""
import sqlite3
import json
import hashlib
from pathlib import Path
from typing import List, Dict, Optional, Any, Union
from datetime import datetime
import logging


class DataStorage:
    """Handles data storage with SQLite and JSON backup"""
    
    def __init__(self, base_path: str = "data"):
        self.base_path = Path(base_path)
        self.base_path.mkdir(exist_ok=True)
        
        # Database path
        self.db_path = self.base_path / "wandering_wheels.db"
        
        # Initialize database
        self._init_database()
        
        self.logger = logging.getLogger(__name__)
    
    def _init_database(self):
        """Initialize SQLite database with required tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create destinations table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS destinations (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                description TEXT,
                state TEXT,
                region TEXT,
                category TEXT,
                attractions TEXT,  -- JSON array
                best_time_to_visit TEXT,
                how_to_reach TEXT,
                things_to_do TEXT,  -- JSON array
                travel_tips TEXT,   -- JSON array
                extracted_locations TEXT,  -- JSON array
                activity_types TEXT,  -- JSON array
                seasonal_info TEXT,   -- JSON array
                key_phrases TEXT,     -- JSON array
                sentiment TEXT,       -- JSON object
                source TEXT,
                source_url TEXT,
                scraped_at TEXT,
                processed_at TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create safety table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS safety_info (
                id TEXT PRIMARY KEY,
                country TEXT,
                region TEXT,
                safety_sections TEXT,  -- JSON array
                general_info TEXT,     -- JSON object
                risk_level INTEGER,
                risk_category TEXT,
                transport_info TEXT,   -- JSON object
                accommodation_info TEXT, -- JSON object
                content TEXT,
                source TEXT,
                source_url TEXT,
                scraped_at TEXT,
                processed_at TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create events table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS events (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                description TEXT,
                date TEXT,
                location TEXT,
                category TEXT,
                extracted_locations TEXT,  -- JSON array
                activity_types TEXT,       -- JSON array
                seasonal_info TEXT,         -- JSON array
                key_phrases TEXT,           -- JSON array
                sentiment TEXT,             -- JSON object
                source TEXT,
                source_url TEXT,
                scraped_at TEXT,
                processed_at TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create crafts_culture table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS crafts_culture (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                description TEXT,
                category TEXT,
                extracted_locations TEXT,  -- JSON array
                activity_types TEXT,       -- JSON array
                key_phrases TEXT,           -- JSON array
                sentiment TEXT,             -- JSON object
                source TEXT,
                source_url TEXT,
                scraped_at TEXT,
                processed_at TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create itineraries table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS itineraries (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                description TEXT,
                duration TEXT,
                duration_days INTEGER,
                destinations TEXT,      -- JSON array
                activities TEXT,        -- JSON array
                extracted_locations TEXT, -- JSON array
                activity_types TEXT,    -- JSON array
                key_phrases TEXT,       -- JSON array
                sentiment TEXT,         -- JSON object
                source TEXT,
                source_url TEXT,
                scraped_at TEXT,
                processed_at TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create blog_posts table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS blog_posts (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                content TEXT,
                author TEXT,
                publish_date TEXT,
                tags TEXT,              -- JSON array
                extracted_locations TEXT, -- JSON array
                activity_types TEXT,    -- JSON array
                key_phrases TEXT,       -- JSON array
                sentiment TEXT,         -- JSON object
                source TEXT,
                source_url TEXT,
                scraped_at TEXT,
                processed_at TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create budget_info table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS budget_info (
                id TEXT PRIMARY KEY,
                title TEXT,
                description TEXT,
                min_cost REAL,
                max_cost REAL,
                avg_cost REAL,
                currency TEXT DEFAULT 'INR',
                currency_details TEXT,  -- JSON array
                extracted_locations TEXT, -- JSON array
                activity_types TEXT,    -- JSON array
                key_phrases TEXT,       -- JSON array
                sentiment TEXT,         -- JSON object
                source TEXT,
                source_url TEXT,
                scraped_at TEXT,
                processed_at TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create search indexes
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_destinations_name ON destinations(name)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_destinations_state ON destinations(state)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_destinations_category ON destinations(category)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_safety_region ON safety_info(region)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_events_location ON events(location)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_itineraries_duration_days ON itineraries(duration_days)')
        
        conn.commit()
        conn.close()
    
    def _generate_id(self, data: Dict) -> str:
        """Generate unique ID for data item"""
        # Create deterministic ID from source_url and key fields
        id_fields = []
        
        if 'source_url' in data:
            id_fields.append(data['source_url'])
        if 'name' in data:
            id_fields.append(data['name'])
        if 'title' in data:
            id_fields.append(data['title'])
        
        id_string = '|'.join(id_fields)
        return hashlib.md5(id_string.encode()).hexdigest()
    
    def _serialize_json(self, data: Union[List, Dict, None]) -> str:
        """Serialize data to JSON string"""
        if data is None:
            return '[]'
        return json.dumps(data, ensure_ascii=False)
    
    def _deserialize_json(self, json_str: str) -> Union[List, Dict]:
        """Deserialize JSON string"""
        try:
            return json.loads(json_str)
        except (json.JSONDecodeError, TypeError):
            return [] if json_str.startswith('[') else {}
    
    async def store_data(self, category: str, items: List[Dict]) -> int:
        """Store data items in appropriate table"""
        if not items:
            return 0
            
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        stored_count = 0
        
        try:
            for item in items:
                try:
                    # Generate ID if not present
                    if 'id' not in item:
                        item['id'] = self._generate_id(item)
                    
                    # Store based on category
                    if category == 'destinations':
                        stored_count += self._store_destination(cursor, item)
                    elif category == 'offbeat_locations':
                        # Store as destinations with offbeat category
                        item['category'] = 'offbeat'
                        stored_count += self._store_destination(cursor, item)
                    elif category == 'safety':
                        stored_count += self._store_safety_info(cursor, item)
                    elif category == 'events':
                        stored_count += self._store_event(cursor, item)
                    elif category == 'crafts_culture':
                        stored_count += self._store_crafts_culture(cursor, item)
                    elif category == 'itineraries':
                        stored_count += self._store_itinerary(cursor, item)
                    elif category == 'blog_posts':
                        stored_count += self._store_blog_post(cursor, item)
                    elif category == 'budget':
                        stored_count += self._store_budget_info(cursor, item)
                    else:
                        self.logger.warning(f"Unknown category: {category}")
                        
                except Exception as e:
                    self.logger.error(f"Error storing item: {e}")
                    continue
            
            conn.commit()
            
        except Exception as e:
            conn.rollback()
            self.logger.error(f"Error storing data for category {category}: {e}")
        finally:
            conn.close()
        
        return stored_count
    
    def _store_destination(self, cursor: sqlite3.Cursor, item: Dict) -> int:
        """Store destination data"""
        cursor.execute('''
            INSERT OR REPLACE INTO destinations (
                id, name, description, state, region, category, attractions,
                best_time_to_visit, how_to_reach, things_to_do, travel_tips,
                extracted_locations, activity_types, seasonal_info, key_phrases,
                sentiment, source, source_url, scraped_at, processed_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            item.get('id'),
            item.get('name', ''),
            item.get('description', ''),
            item.get('state', ''),
            item.get('region', ''),
            item.get('category', 'destination'),
            self._serialize_json(item.get('attractions', [])),
            item.get('best_time_to_visit', ''),
            item.get('how_to_reach', ''),
            self._serialize_json(item.get('things_to_do', [])),
            self._serialize_json(item.get('travel_tips', [])),
            self._serialize_json(item.get('extracted_locations', [])),
            self._serialize_json(item.get('activity_types', [])),
            self._serialize_json(item.get('seasonal_info', [])),
            self._serialize_json(item.get('key_phrases', [])),
            self._serialize_json(item.get('sentiment', {})),
            item.get('source', ''),
            item.get('source_url', ''),
            item.get('scraped_at', ''),
            item.get('processed_at', '')
        ))
        
        return 1
    
    def _store_safety_info(self, cursor: sqlite3.Cursor, item: Dict) -> int:
        """Store safety information"""
        cursor.execute('''
            INSERT OR REPLACE INTO safety_info (
                id, country, region, safety_sections, general_info,
                risk_level, risk_category, transport_info, accommodation_info,
                content, source, source_url, scraped_at, processed_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            item.get('id'),
            item.get('country', 'India'),
            item.get('region', ''),
            self._serialize_json(item.get('safety_sections', [])),
            self._serialize_json(item.get('general_info', {})),
            item.get('risk_level', 0),
            item.get('risk_category', 'low'),
            self._serialize_json(item.get('transport_info', {})),
            self._serialize_json(item.get('accommodation_info', {})),
            item.get('content', ''),
            item.get('source', ''),
            item.get('source_url', ''),
            item.get('scraped_at', ''),
            item.get('processed_at', '')
        ))
        
        return 1
    
    def _store_event(self, cursor: sqlite3.Cursor, item: Dict) -> int:
        """Store event information"""
        cursor.execute('''
            INSERT OR REPLACE INTO events (
                id, name, description, date, location, category,
                extracted_locations, activity_types, seasonal_info,
                key_phrases, sentiment, source, source_url, scraped_at, processed_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            item.get('id'),
            item.get('name', ''),
            item.get('description', ''),
            item.get('date', ''),
            item.get('location', ''),
            item.get('category', 'event'),
            self._serialize_json(item.get('extracted_locations', [])),
            self._serialize_json(item.get('activity_types', [])),
            self._serialize_json(item.get('seasonal_info', [])),
            self._serialize_json(item.get('key_phrases', [])),
            self._serialize_json(item.get('sentiment', {})),
            item.get('source', ''),
            item.get('source_url', ''),
            item.get('scraped_at', ''),
            item.get('processed_at', '')
        ))
        
        return 1
    
    def _store_crafts_culture(self, cursor: sqlite3.Cursor, item: Dict) -> int:
        """Store crafts and culture information"""
        cursor.execute('''
            INSERT OR REPLACE INTO crafts_culture (
                id, title, description, category, extracted_locations,
                activity_types, key_phrases, sentiment, source, source_url,
                scraped_at, processed_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            item.get('id'),
            item.get('title', ''),
            item.get('description', ''),
            item.get('category', 'culture'),
            self._serialize_json(item.get('extracted_locations', [])),
            self._serialize_json(item.get('activity_types', [])),
            self._serialize_json(item.get('key_phrases', [])),
            self._serialize_json(item.get('sentiment', {})),
            item.get('source', ''),
            item.get('source_url', ''),
            item.get('scraped_at', ''),
            item.get('processed_at', '')
        ))
        
        return 1
    
    def _store_itinerary(self, cursor: sqlite3.Cursor, item: Dict) -> int:
        """Store itinerary information"""
        cursor.execute('''
            INSERT OR REPLACE INTO itineraries (
                id, title, description, duration, duration_days, destinations,
                activities, extracted_locations, activity_types, key_phrases,
                sentiment, source, source_url, scraped_at, processed_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            item.get('id'),
            item.get('title', ''),
            item.get('description', ''),
            item.get('duration', ''),
            item.get('duration_days', 0),
            self._serialize_json(item.get('destinations', [])),
            self._serialize_json(item.get('activities', [])),
            self._serialize_json(item.get('extracted_locations', [])),
            self._serialize_json(item.get('activity_types', [])),
            self._serialize_json(item.get('key_phrases', [])),
            self._serialize_json(item.get('sentiment', {})),
            item.get('source', ''),
            item.get('source_url', ''),
            item.get('scraped_at', ''),
            item.get('processed_at', '')
        ))
        
        return 1
    
    def _store_blog_post(self, cursor: sqlite3.Cursor, item: Dict) -> int:
        """Store blog post information"""
        cursor.execute('''
            INSERT OR REPLACE INTO blog_posts (
                id, title, content, author, publish_date, tags,
                extracted_locations, activity_types, key_phrases, sentiment,
                source, source_url, scraped_at, processed_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            item.get('id'),
            item.get('title', ''),
            item.get('content', ''),
            item.get('author', ''),
            item.get('publish_date', ''),
            self._serialize_json(item.get('tags', [])),
            self._serialize_json(item.get('extracted_locations', [])),
            self._serialize_json(item.get('activity_types', [])),
            self._serialize_json(item.get('key_phrases', [])),
            self._serialize_json(item.get('sentiment', {})),
            item.get('source', ''),
            item.get('source_url', ''),
            item.get('scraped_at', ''),
            item.get('processed_at', '')
        ))
        
        return 1
    
    def _store_budget_info(self, cursor: sqlite3.Cursor, item: Dict) -> int:
        """Store budget information"""
        cursor.execute('''
            INSERT OR REPLACE INTO budget_info (
                id, title, description, min_cost, max_cost, avg_cost,
                currency, currency_details, extracted_locations, activity_types,
                key_phrases, sentiment, source, source_url, scraped_at, processed_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            item.get('id'),
            item.get('title', ''),
            item.get('description', ''),
            item.get('min_cost', 0),
            item.get('max_cost', 0),
            item.get('avg_cost', 0),
            item.get('currency', 'INR'),
            self._serialize_json(item.get('currency_details', [])),
            self._serialize_json(item.get('extracted_locations', [])),
            self._serialize_json(item.get('activity_types', [])),
            self._serialize_json(item.get('key_phrases', [])),
            self._serialize_json(item.get('sentiment', {})),
            item.get('source', ''),
            item.get('source_url', ''),
            item.get('scraped_at', ''),
            item.get('processed_at', '')
        ))
        
        return 1
    
    def get_destinations(self, limit: int = 100, offset: int = 0, 
                        state: str = None, category: str = None) -> List[Dict]:
        """Retrieve destinations with optional filters"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        query = "SELECT * FROM destinations"
        params = []
        
        if state or category:
            conditions = []
            if state:
                conditions.append("state = ?")
                params.append(state)
            if category:
                conditions.append("category = ?")
                params.append(category)
            
            query += " WHERE " + " AND ".join(conditions)
        
        query += " ORDER BY name LIMIT ? OFFSET ?"
        params.extend([limit, offset])
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        
        # Get column names
        columns = [description[0] for description in cursor.description]
        
        # Convert to dictionaries
        destinations = []
        for row in rows:
            dest_dict = dict(zip(columns, row))
            
            # Deserialize JSON fields
            json_fields = [
                'attractions', 'things_to_do', 'travel_tips', 'extracted_locations',
                'activity_types', 'seasonal_info', 'key_phrases', 'sentiment'
            ]
            
            for field in json_fields:
                if field in dest_dict:
                    dest_dict[field] = self._deserialize_json(dest_dict[field])
            
            destinations.append(dest_dict)
        
        conn.close()
        return destinations
    
    def get_safety_info(self, region: str = None, limit: int = 50) -> List[Dict]:
        """Retrieve safety information"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        query = "SELECT * FROM safety_info"
        params = []
        
        if region:
            query += " WHERE region = ?"
            params.append(region)
        
        query += " ORDER BY created_at DESC LIMIT ?"
        params.append(limit)
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        
        columns = [description[0] for description in cursor.description]
        
        safety_info = []
        for row in rows:
            safety_dict = dict(zip(columns, row))
            
            # Deserialize JSON fields
            json_fields = [
                'safety_sections', 'general_info', 'transport_info', 'accommodation_info'
            ]
            
            for field in json_fields:
                if field in safety_dict:
                    safety_dict[field] = self._deserialize_json(safety_dict[field])
            
            safety_info.append(safety_dict)
        
        conn.close()
        return safety_info
    
    def get_itineraries(self, duration_days: int = None, limit: int = 50) -> List[Dict]:
        """Retrieve itineraries"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        query = "SELECT * FROM itineraries"
        params = []
        
        if duration_days:
            query += " WHERE duration_days = ?"
            params.append(duration_days)
        
        query += " ORDER BY created_at DESC LIMIT ?"
        params.append(limit)
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        
        columns = [description[0] for description in cursor.description]
        
        itineraries = []
        for row in rows:
            itinerary_dict = dict(zip(columns, row))
            
            # Deserialize JSON fields
            json_fields = [
                'destinations', 'activities', 'extracted_locations',
                'activity_types', 'key_phrases', 'sentiment'
            ]
            
            for field in json_fields:
                if field in itinerary_dict:
                    itinerary_dict[field] = self._deserialize_json(itinerary_dict[field])
            
            itineraries.append(itinerary_dict)
        
        conn.close()
        return itineraries
    
    def search_data(self, query: str, category: str = None, limit: int = 20) -> List[Dict]:
        """Search across all data categories"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        results = []
        
        # Define tables to search
        tables = {
            'destinations': ['name', 'description'],
            'safety_info': ['content'],
            'events': ['name', 'description'],
            'crafts_culture': ['title', 'description'],
            'itineraries': ['title', 'description'],
            'blog_posts': ['title', 'content'],
            'budget_info': ['title', 'description']
        }
        
        search_query = f"%{query}%"
        
        for table_name, search_fields in tables.items():
            if category and table_name != category:
                continue
                
            # Build search query for this table
            field_queries = [f"{field} LIKE ?" for field in search_fields]
            table_query = f"SELECT * FROM {table_name} WHERE {' OR '.join(field_queries)} LIMIT ?"
            
            params = [search_query] * len(search_fields) + [limit // len(tables)]
            
            try:
                cursor.execute(table_query, params)
                rows = cursor.fetchall()
                
                if rows:
                    columns = [description[0] for description in cursor.description]
                    
                    for row in rows:
                        item_dict = dict(zip(columns, row))
                        item_dict['table'] = table_name  # Add source table
                        
                        # Deserialize JSON fields
                        for field in item_dict:
                            if field.endswith('_info') or field.endswith('_locations') or field.endswith('_types') or field.endswith('_phrases') or field == 'sentiment':
                                try:
                                    item_dict[field] = self._deserialize_json(item_dict[field])
                                except:
                                    pass
                        
                        results.append(item_dict)
                        
            except sqlite3.Error as e:
                self.logger.error(f"Error searching in table {table_name}: {e}")
        
        conn.close()
        return results
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get database statistics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        stats = {}
        
        # Get counts for each table
        tables = ['destinations', 'safety_info', 'events', 'crafts_culture', 'itineraries', 'blog_posts', 'budget_info']
        
        for table in tables:
            try:
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                count = cursor.fetchone()[0]
                stats[f"{table}_count"] = count
            except sqlite3.Error:
                stats[f"{table}_count"] = 0
        
        # Get unique states
        try:
            cursor.execute("SELECT COUNT(DISTINCT state) FROM destinations WHERE state != ''")
            stats['unique_states'] = cursor.fetchone()[0]
        except sqlite3.Error:
            stats['unique_states'] = 0
        
        # Get unique regions for safety
        try:
            cursor.execute("SELECT COUNT(DISTINCT region) FROM safety_info WHERE region != ''")
            stats['unique_regions'] = cursor.fetchone()[0]
        except sqlite3.Error:
            stats['unique_regions'] = 0
        
        conn.close()
        return stats
