"""
Database configuration and connection management.
Supports both Supabase (production) and local JSON fallback (development).
"""
import os
from typing import Optional
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()

class DatabaseConfig:
    """Database configuration manager"""
    
    def __init__(self):
        self.use_supabase = os.getenv('USE_SUPABASE', 'false').lower() == 'true'
        self.supabase_url = os.getenv('SUPABASE_URL', '')
        self.supabase_key = os.getenv('SUPABASE_KEY', '')
        self.client: Optional[Client] = None
        
        if self.use_supabase and self.supabase_url and self.supabase_key:
            try:
                self.client = create_client(self.supabase_url, self.supabase_key)
                # Test connection
                self._test_connection()
            except Exception as e:
                print(f"Warning: Could not connect to Supabase: {e}")
                print("Falling back to local JSON storage")
                self.use_supabase = False
                self.client = None
    
    def _test_connection(self):
        """Test database connection"""
        if self.client:
            try:
                # Simple query to test connection
                self.client.table('invoices').select('id').limit(1).execute()
            except Exception as e:
                print(f"Database connection test failed: {e}")
                raise
    
    def get_client(self) -> Optional[Client]:
        """Get Supabase client if available"""
        return self.client if self.use_supabase else None
    
    def is_supabase_enabled(self) -> bool:
        """Check if Supabase is enabled and connected"""
        return self.use_supabase and self.client is not None

# Global database config instance
db_config = DatabaseConfig()

