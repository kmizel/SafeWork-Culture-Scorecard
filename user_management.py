#!/usr/bin/env python3
"""
User Management System for Supplemental Form Scraper
Handles user authentication and document-based client identification
"""

import os
import json
import hashlib
import secrets
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from pathlib import Path
import sqlite3
from contextlib import contextmanager

@dataclass
class User:
    """User data structure"""
    user_id: str
    username: str
    email: str
    password_hash: str
    salt: str
    created_date: str
    last_login: Optional[str] = None
    is_active: bool = True
    role: str = "user"
    client_name: Optional[str] = None
    documents_processed: int = 0

@dataclass
class ClientDocument:
    """Document data structure for client identification"""
    document_id: str
    user_id: str
    filename: str
    file_path: str
    upload_date: str
    document_type: str
    extracted_client_name: Optional[str] = None
    confidence_score: float = 0.0
    processing_status: str = "pending"
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}

class UserManager:
    """Manages user authentication and client identification"""
    
    def __init__(self, db_path: str = "users.db"):
        self.db_path = db_path
        self.logger = self._setup_logging()
        self._init_database()
    
    def _setup_logging(self) -> logging.Logger:
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('user_management.log'),
                logging.StreamHandler()
            ]
        )
        return logging.getLogger(__name__)
    
    def _init_database(self):
        """Initialize SQLite database with tables"""
        with self._get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Create users table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    user_id TEXT PRIMARY KEY,
                    username TEXT UNIQUE NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    salt TEXT NOT NULL,
                    created_date TEXT NOT NULL,
                    last_login TEXT,
                    is_active BOOLEAN DEFAULT 1,
                    role TEXT DEFAULT 'user',
                    client_name TEXT,
                    documents_processed INTEGER DEFAULT 0
                )
            ''')
            
            # Create documents table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS documents (
                    document_id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    filename TEXT NOT NULL,
                    file_path TEXT NOT NULL,
                    upload_date TEXT NOT NULL,
                    document_type TEXT,
                    extracted_client_name TEXT,
                    confidence_score REAL DEFAULT 0.0,
                    processing_status TEXT DEFAULT 'pending',
                    metadata TEXT,
                    FOREIGN KEY (user_id) REFERENCES users (user_id)
                )
            ''')
            
            # Create sessions table for authentication
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS sessions (
                    session_id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    created_date TEXT NOT NULL,
                    expires_date TEXT NOT NULL,
                    is_active BOOLEAN DEFAULT 1,
                    FOREIGN KEY (user_id) REFERENCES users (user_id)
                )
            ''')
            
            conn.commit()
    
    @contextmanager
    def _get_db_connection(self):
        """Database connection context manager"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()
    
    def _hash_password(self, password: str, salt: str = None) -> Tuple[str, str]:
        """Hash password with salt"""
        if salt is None:
            salt = secrets.token_hex(16)
        
        # Combine password and salt
        combined = password + salt
        # Create hash
        hash_obj = hashlib.sha256(combined.encode())
        password_hash = hash_obj.hexdigest()
        
        return password_hash, salt
    
    def _verify_password(self, password: str, stored_hash: str, salt: str) -> bool:
        """Verify password against stored hash"""
        password_hash, _ = self._hash_password(password, salt)
        return password_hash == stored_hash
    
    def create_user(self, username: str, email: str, password: str, role: str = "user") -> Optional[str]:
        """Create a new user account"""
        try:
            # Check if username or email already exists
            with self._get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT user_id FROM users WHERE username = ? OR email = ?", (username, email))
                if cursor.fetchone():
                    self.logger.warning(f"Username or email already exists: {username}")
                    return None
            
            # Generate user ID and hash password
            user_id = secrets.token_hex(16)
            password_hash, salt = self._hash_password(password)
            created_date = datetime.now().isoformat()
            
            # Insert new user
            with self._get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO users (user_id, username, email, password_hash, salt, created_date, role)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (user_id, username, email, password_hash, salt, created_date, role))
                conn.commit()
            
            self.logger.info(f"Created new user: {username}")
            return user_id
            
        except Exception as e:
            self.logger.error(f"Error creating user {username}: {e}")
            return None
    
    def authenticate_user(self, username: str, password: str) -> Optional[str]:
        """Authenticate user and return user_id if successful"""
        try:
            with self._get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT user_id, password_hash, salt FROM users WHERE username = ? AND is_active = 1", (username,))
                result = cursor.fetchone()
                
                if result and self._verify_password(password, result['password_hash'], result['salt']):
                    # Update last login
                    cursor.execute("UPDATE users SET last_login = ? WHERE user_id = ?", 
                                 (datetime.now().isoformat(), result['user_id']))
                    conn.commit()
                    
                    self.logger.info(f"User authenticated: {username}")
                    return result['user_id']
                
                self.logger.warning(f"Authentication failed for user: {username}")
                return None
                
        except Exception as e:
            self.logger.error(f"Error authenticating user {username}: {e}")
            return None
    
    def create_session(self, user_id: str, duration_hours: int = 24) -> Optional[str]:
        """Create a new session for authenticated user"""
        try:
            session_id = secrets.token_hex(32)
            created_date = datetime.now().isoformat()
            expires_date = (datetime.now() + timedelta(hours=duration_hours)).isoformat()
            
            with self._get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO sessions (session_id, user_id, created_date, expires_date)
                    VALUES (?, ?, ?, ?)
                ''', (session_id, user_id, created_date, expires_date))
                conn.commit()
            
            return session_id
            
        except Exception as e:
            self.logger.error(f"Error creating session for user {user_id}: {e}")
            return None
    
    def validate_session(self, session_id: str) -> Optional[str]:
        """Validate session and return user_id if valid"""
        try:
            with self._get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT user_id FROM sessions 
                    WHERE session_id = ? AND is_active = 1 AND expires_date > ?
                ''', (session_id, datetime.now().isoformat()))
                
                result = cursor.fetchone()
                if result:
                    return result['user_id']
                
                return None
                
        except Exception as e:
            self.logger.error(f"Error validating session {session_id}: {e}")
            return None
    
    def get_user(self, user_id: str) -> Optional[User]:
        """Get user by ID"""
        try:
            with self._get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
                result = cursor.fetchone()
                
                if result:
                    return User(
                        user_id=result['user_id'],
                        username=result['username'],
                        email=result['email'],
                        password_hash=result['password_hash'],
                        salt=result['salt'],
                        created_date=result['created_date'],
                        last_login=result['last_login'],
                        is_active=bool(result['is_active']),
                        role=result['role'],
                        client_name=result['client_name'],
                        documents_processed=result['documents_processed']
                    )
                
                return None
                
        except Exception as e:
            self.logger.error(f"Error getting user {user_id}: {e}")
            return None
    
    def update_client_name(self, user_id: str, client_name: str) -> bool:
        """Update client name for user based on document analysis"""
        try:
            with self._get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("UPDATE users SET client_name = ? WHERE user_id = ?", (client_name, user_id))
                conn.commit()
            
            self.logger.info(f"Updated client name for user {user_id}: {client_name}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error updating client name for user {user_id}: {e}")
            return False
    
    def add_document(self, user_id: str, filename: str, file_path: str, document_type: str = None) -> Optional[str]:
        """Add a new document for processing"""
        try:
            document_id = secrets.token_hex(16)
            upload_date = datetime.now().isoformat()
            
            with self._get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO documents (document_id, user_id, filename, file_path, upload_date, document_type)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (document_id, user_id, filename, file_path, upload_date, document_type))
                conn.commit()
            
            self.logger.info(f"Added document {filename} for user {user_id}")
            return document_id
            
        except Exception as e:
            self.logger.error(f"Error adding document for user {user_id}: {e}")
            return None
    
    def update_document_processing(self, document_id: str, extracted_client_name: str = None, 
                                 confidence_score: float = 0.0, status: str = "completed") -> bool:
        """Update document processing results"""
        try:
            with self._get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE documents 
                    SET extracted_client_name = ?, confidence_score = ?, processing_status = ?
                    WHERE document_id = ?
                ''', (extracted_client_name, confidence_score, status, document_id))
                conn.commit()
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error updating document {document_id}: {e}")
            return False
    
    def get_user_documents(self, user_id: str) -> List[ClientDocument]:
        """Get all documents for a user"""
        try:
            with self._get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM documents WHERE user_id = ? ORDER BY upload_date DESC", (user_id,))
                results = cursor.fetchall()
                
                documents = []
                for result in results:
                    metadata = json.loads(result['metadata']) if result['metadata'] else {}
                    documents.append(ClientDocument(
                        document_id=result['document_id'],
                        user_id=result['user_id'],
                        filename=result['filename'],
                        file_path=result['file_path'],
                        upload_date=result['upload_date'],
                        document_type=result['document_type'],
                        extracted_client_name=result['extracted_client_name'],
                        confidence_score=result['confidence_score'],
                        processing_status=result['processing_status'],
                        metadata=metadata
                    ))
                
                return documents
                
        except Exception as e:
            self.logger.error(f"Error getting documents for user {user_id}: {e}")
            return []
    
    def determine_client_name_from_documents(self, user_id: str) -> Optional[str]:
        """Determine client name based on processed documents"""
        try:
            documents = self.get_user_documents(user_id)
            
            # Find documents with extracted client names
            client_names = []
            for doc in documents:
                if doc.extracted_client_name and doc.confidence_score > 0.7:
                    client_names.append((doc.extracted_client_name, doc.confidence_score))
            
            if not client_names:
                return None
            
            # Sort by confidence score and return the highest
            client_names.sort(key=lambda x: x[1], reverse=True)
            best_client_name = client_names[0][0]
            
            # Update user's client name
            self.update_client_name(user_id, best_client_name)
            
            return best_client_name
            
        except Exception as e:
            self.logger.error(f"Error determining client name for user {user_id}: {e}")
            return None
    
    def get_user_statistics(self, user_id: str) -> Dict[str, Any]:
        """Get user statistics including document processing"""
        try:
            with self._get_db_connection() as conn:
                cursor = conn.cursor()
                
                # Get user info
                cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
                user_result = cursor.fetchone()
                
                if not user_result:
                    return {}
                
                # Get document statistics
                cursor.execute('''
                    SELECT 
                        COUNT(*) as total_documents,
                        COUNT(CASE WHEN processing_status = 'completed' THEN 1 END) as processed_documents,
                        COUNT(CASE WHEN extracted_client_name IS NOT NULL THEN 1 END) as documents_with_client_name,
                        AVG(confidence_score) as avg_confidence
                    FROM documents 
                    WHERE user_id = ?
                ''', (user_id,))
                
                doc_stats = cursor.fetchone()
                
                return {
                    "user_id": user_id,
                    "username": user_result['username'],
                    "email": user_result['email'],
                    "client_name": user_result['client_name'],
                    "created_date": user_result['created_date'],
                    "last_login": user_result['last_login'],
                    "total_documents": doc_stats['total_documents'],
                    "processed_documents": doc_stats['processed_documents'],
                    "documents_with_client_name": doc_stats['documents_with_client_name'],
                    "average_confidence": doc_stats['avg_confidence'] or 0.0
                }
                
        except Exception as e:
            self.logger.error(f"Error getting statistics for user {user_id}: {e}")
            return {}
    
    def delete_user(self, user_id: str) -> bool:
        """Delete user and all associated data"""
        try:
            with self._get_db_connection() as conn:
                cursor = conn.cursor()
                
                # Delete user's documents
                cursor.execute("DELETE FROM documents WHERE user_id = ?", (user_id,))
                
                # Delete user's sessions
                cursor.execute("DELETE FROM sessions WHERE user_id = ?", (user_id,))
                
                # Delete user
                cursor.execute("DELETE FROM users WHERE user_id = ?", (user_id,))
                
                conn.commit()
            
            self.logger.info(f"Deleted user {user_id}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error deleting user {user_id}: {e}")
            return False
    
    def list_all_users(self) -> List[Dict[str, Any]]:
        """List all users (admin function)"""
        try:
            with self._get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT u.*, 
                           COUNT(d.document_id) as document_count,
                           COUNT(CASE WHEN d.processing_status = 'completed' THEN 1 END) as processed_count
                    FROM users u
                    LEFT JOIN documents d ON u.user_id = d.user_id
                    GROUP BY u.user_id
                    ORDER BY u.created_date DESC
                ''')
                
                results = cursor.fetchall()
                users = []
                
                for result in results:
                    users.append({
                        "user_id": result['user_id'],
                        "username": result['username'],
                        "email": result['email'],
                        "created_date": result['created_date'],
                        "last_login": result['last_login'],
                        "is_active": bool(result['is_active']),
                        "role": result['role'],
                        "client_name": result['client_name'],
                        "document_count": result['document_count'],
                        "processed_count": result['processed_count']
                    })
                
                return users
                
        except Exception as e:
            self.logger.error(f"Error listing users: {e}")
            return []
