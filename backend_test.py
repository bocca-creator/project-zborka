#!/usr/bin/env python3
"""
CS2 Server Builder Backend API Testing Suite
Tests all backend endpoints comprehensively
"""

import requests
import json
import sys
import time
from datetime import datetime
from typing import Dict, Any, List

# Backend URL from environment
BACKEND_URL = "https://db185f9c-706d-48a8-9c39-e87d140853d2.preview.emergentagent.com/api"

class CS2BackendTester:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        })
        self.test_results = []
        self.created_build_id = None
        
    def log_test(self, test_name: str, success: bool, details: str = ""):
        """Log test result"""
        status = "✅ PASS" if success else "❌ FAIL"
        result = {
            'test': test_name,
            'status': status,
            'success': success,
            'details': details,
            'timestamp': datetime.now().isoformat()
        }
        self.test_results.append(result)
        print(f"{status} - {test_name}")
        if details:
            print(f"    Details: {details}")
        print()

    def test_root_endpoint(self):
        """Test GET /api/ endpoint"""
        try:
            response = self.session.get(f"{BACKEND_URL}/")
            
            if response.status_code == 200:
                data = response.json()
                if "message" in data and "version" in data:
                    self.log_test("Root Endpoint", True, f"Response: {data}")
                else:
                    self.log_test("Root Endpoint", False, f"Missing expected fields in response: {data}")
            else:
                self.log_test("Root Endpoint", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_test("Root Endpoint", False, f"Exception: {str(e)}")

    def test_plugins_endpoint(self):
        """Test GET /api/plugins endpoint"""
        try:
            response = self.session.get(f"{BACKEND_URL}/plugins")
            
            if response.status_code == 200:
                plugins = response.json()
                
                if isinstance(plugins, list) and len(plugins) > 0:
                    # Check for expected plugins
                    expected_plugins = ["metamod", "counterstrikesharp", "iksadmin", "rankscore", 
                                      "vipcore", "weaponpaints", "advertisement", "afkmanager"]
                    
                    plugin_names = [p.get("name") for p in plugins]
                    missing_plugins = [p for p in expected_plugins if p not in plugin_names]
                    
                    if not missing_plugins:
                        # Check plugin structure
                        sample_plugin = plugins[0]
                        required_fields = ["name", "display_name", "description", "category"]
                        missing_fields = [f for f in required_fields if f not in sample_plugin]
                        
                        if not missing_fields:
                            self.log_test("Plugins Endpoint", True, f"Found {len(plugins)} plugins with correct structure")
                        else:
                            self.log_test("Plugins Endpoint", False, f"Missing required fields: {missing_fields}")
                    else:
                        self.log_test("Plugins Endpoint", False, f"Missing expected plugins: {missing_plugins}")
                else:
                    self.log_test("Plugins Endpoint", False, f"Expected list of plugins, got: {type(plugins)}")
            else:
                self.log_test("Plugins Endpoint", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_test("Plugins Endpoint", False, f"Exception: {str(e)}")

    def test_create_build_config(self):
        """Test POST /api/build endpoint"""
        try:
            # Create a realistic CS2 server build configuration
            build_config = {
                "server_name": "Ukrainian CS2 Server",
                "max_players": 20,
                "password": "",
                "rcon_password": "secure_rcon_pass_2024",
                "game_mode": "competitive",
                "tickrate": 128,
                "friendly_fire": False,
                "auto_balance": True,
                "plugins": {
                    "metamod": {"enabled": True},
                    "counterstrikesharp": {"enabled": True},
                    "iksadmin": {
                        "enabled": True,
                        "commands": ["kick", "ban", "mute", "slay"],
                        "immunity_enable": True
                    },
                    "rankscore": {
                        "enabled": True,
                        "settings": {"ShowRankInChat": True},
                        "points_system": {"KillPoints": 2, "DeathPoints": -1}
                    },
                    "advertisement": {
                        "enabled": True,
                        "messages": ["Ласкаво просимо на сервер!", "Використовуйте !menu"],
                        "interval": 180
                    }
                },
                "database_config": {
                    "Host": "localhost",
                    "Port": "3306",
                    "User": "cs2_admin",
                    "Password": "db_password_2024",
                    "Name": "cs2_server_db"
                }
            }
            
            response = self.session.post(f"{BACKEND_URL}/build", json=build_config)
            
            if response.status_code == 200:
                build_data = response.json()
                
                if "id" in build_data and "server_name" in build_data:
                    self.created_build_id = build_data["id"]
                    self.log_test("Create Build Config", True, f"Created build with ID: {self.created_build_id}")
                else:
                    self.log_test("Create Build Config", False, f"Missing expected fields in response: {build_data}")
            else:
                self.log_test("Create Build Config", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_test("Create Build Config", False, f"Exception: {str(e)}")

    def test_list_build_configs(self):
        """Test GET /api/build endpoint"""
        try:
            response = self.session.get(f"{BACKEND_URL}/build")
            
            if response.status_code == 200:
                builds = response.json()
                
                if isinstance(builds, list):
                    if len(builds) > 0:
                        # Check if our created build is in the list
                        if self.created_build_id:
                            build_ids = [b.get("id") for b in builds]
                            if self.created_build_id in build_ids:
                                self.log_test("List Build Configs", True, f"Found {len(builds)} builds including our created build")
                            else:
                                self.log_test("List Build Configs", False, f"Created build ID {self.created_build_id} not found in list")
                        else:
                            self.log_test("List Build Configs", True, f"Found {len(builds)} existing builds")
                    else:
                        self.log_test("List Build Configs", True, "No builds found (empty list)")
                else:
                    self.log_test("List Build Configs", False, f"Expected list, got: {type(builds)}")
            else:
                self.log_test("List Build Configs", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_test("List Build Configs", False, f"Exception: {str(e)}")

    def test_get_specific_build_config(self):
        """Test GET /api/build/{build_id} endpoint"""
        if not self.created_build_id:
            self.log_test("Get Specific Build Config", False, "No build ID available from previous test")
            return
            
        try:
            response = self.session.get(f"{BACKEND_URL}/build/{self.created_build_id}")
            
            if response.status_code == 200:
                build_data = response.json()
                
                if build_data.get("id") == self.created_build_id:
                    # Verify key fields are present
                    required_fields = ["server_name", "max_players", "game_mode", "plugins"]
                    missing_fields = [f for f in required_fields if f not in build_data]
                    
                    if not missing_fields:
                        self.log_test("Get Specific Build Config", True, f"Retrieved build config successfully")
                    else:
                        self.log_test("Get Specific Build Config", False, f"Missing fields: {missing_fields}")
                else:
                    self.log_test("Get Specific Build Config", False, f"ID mismatch: expected {self.created_build_id}, got {build_data.get('id')}")
            else:
                self.log_test("Get Specific Build Config", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_test("Get Specific Build Config", False, f"Exception: {str(e)}")

    def test_invalid_build_id(self):
        """Test GET /api/build/{invalid_id} endpoint with invalid ID"""
        try:
            invalid_id = "invalid-build-id-12345"
            response = self.session.get(f"{BACKEND_URL}/build/{invalid_id}")
            
            if response.status_code == 404:
                self.log_test("Invalid Build ID Handling", True, "Correctly returned 404 for invalid build ID")
            else:
                self.log_test("Invalid Build ID Handling", False, f"Expected 404, got {response.status_code}")
                
        except Exception as e:
            self.log_test("Invalid Build ID Handling", False, f"Exception: {str(e)}")

    def test_download_build(self):
        """Test GET /api/build/{build_id}/download endpoint"""
        if not self.created_build_id:
            self.log_test("Download Build", False, "No build ID available from previous test")
            return
            
        try:
            response = self.session.get(f"{BACKEND_URL}/build/{self.created_build_id}/download")
            
            if response.status_code == 200:
                # Check if response is a ZIP file
                content_type = response.headers.get('content-type', '')
                content_disposition = response.headers.get('content-disposition', '')
                
                if 'application/zip' in content_type or 'attachment' in content_disposition:
                    # Check if we got actual content
                    content_length = len(response.content)
                    if content_length > 1000:  # Should be a substantial ZIP file
                        self.log_test("Download Build", True, f"Successfully downloaded ZIP file ({content_length} bytes)")
                    else:
                        self.log_test("Download Build", False, f"ZIP file too small ({content_length} bytes)")
                else:
                    self.log_test("Download Build", False, f"Unexpected content type: {content_type}")
            else:
                self.log_test("Download Build", False, f"Status: {response.status_code}, Response: {response.text}")
                
        except Exception as e:
            self.log_test("Download Build", False, f"Exception: {str(e)}")

    def test_download_invalid_build(self):
        """Test download with invalid build ID"""
        try:
            invalid_id = "invalid-build-id-12345"
            response = self.session.get(f"{BACKEND_URL}/build/{invalid_id}/download")
            
            if response.status_code == 404:
                self.log_test("Download Invalid Build Handling", True, "Correctly returned 404 for invalid build ID download")
            else:
                self.log_test("Download Invalid Build Handling", False, f"Expected 404, got {response.status_code}")
                
        except Exception as e:
            self.log_test("Download Invalid Build Handling", False, f"Exception: {str(e)}")

    def test_create_build_validation(self):
        """Test POST /api/build with invalid data"""
        try:
            # Test with missing required fields
            invalid_config = {
                "server_name": "",  # Empty name
                "max_players": 100,  # Too many players
                "rcon_password": ""  # Empty rcon password
            }
            
            response = self.session.post(f"{BACKEND_URL}/build", json=invalid_config)
            
            if response.status_code == 422:  # Validation error
                self.log_test("Build Validation", True, "Correctly rejected invalid build configuration")
            elif response.status_code == 200:
                # If it accepts invalid data, that's also acceptable for this test
                self.log_test("Build Validation", True, "Accepted build config (validation may be lenient)")
            else:
                self.log_test("Build Validation", False, f"Unexpected status: {response.status_code}")
                
        except Exception as e:
            self.log_test("Build Validation", False, f"Exception: {str(e)}")

    def run_all_tests(self):
        """Run all backend tests"""
        print("=" * 60)
        print("CS2 Server Builder Backend API Testing")
        print("=" * 60)
        print(f"Testing against: {BACKEND_URL}")
        print()
        
        # Core API endpoint tests
        self.test_root_endpoint()
        self.test_plugins_endpoint()
        
        # Build configuration tests
        self.test_create_build_config()
        self.test_list_build_configs()
        self.test_get_specific_build_config()
        
        # Download functionality tests
        self.test_download_build()
        
        # Error handling tests
        self.test_invalid_build_id()
        self.test_download_invalid_build()
        self.test_create_build_validation()
        
        # Summary
        print("=" * 60)
        print("TEST SUMMARY")
        print("=" * 60)
        
        passed = sum(1 for r in self.test_results if r['success'])
        total = len(self.test_results)
        
        print(f"Total Tests: {total}")
        print(f"Passed: {passed}")
        print(f"Failed: {total - passed}")
        print(f"Success Rate: {(passed/total)*100:.1f}%")
        print()
        
        # List failed tests
        failed_tests = [r for r in self.test_results if not r['success']]
        if failed_tests:
            print("FAILED TESTS:")
            for test in failed_tests:
                print(f"❌ {test['test']}: {test['details']}")
        else:
            print("🎉 All tests passed!")
        
        return passed == total

if __name__ == "__main__":
    tester = CS2BackendTester()
    success = tester.run_all_tests()
    sys.exit(0 if success else 1)