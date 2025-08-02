#!/usr/bin/env python3
"""
Extended CS2 Server Builder Backend API Testing
Additional tests for plugin configurations and build generation
"""

import requests
import json
import sys
import zipfile
import io
from datetime import datetime

# Backend URL from environment
BACKEND_URL = "https://db185f9c-706d-48a8-9c39-e87d140853d2.preview.emergentagent.com/api"

class ExtendedCS2BackendTester:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        })
        self.test_results = []
        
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

    def test_plugin_categories(self):
        """Test that plugins are properly categorized"""
        try:
            response = self.session.get(f"{BACKEND_URL}/plugins")
            
            if response.status_code == 200:
                plugins = response.json()
                
                # Check for expected categories
                expected_categories = ["framework", "administration", "statistics", "vip", "skins", "chat", "moderation"]
                found_categories = set(p.get("category") for p in plugins)
                
                missing_categories = [cat for cat in expected_categories if cat not in found_categories]
                
                if not missing_categories:
                    self.log_test("Plugin Categories", True, f"All expected categories found: {sorted(found_categories)}")
                else:
                    self.log_test("Plugin Categories", False, f"Missing categories: {missing_categories}")
            else:
                self.log_test("Plugin Categories", False, f"Failed to get plugins: {response.status_code}")
                
        except Exception as e:
            self.log_test("Plugin Categories", False, f"Exception: {str(e)}")

    def test_database_required_plugins(self):
        """Test that database-required plugins are marked correctly"""
        try:
            response = self.session.get(f"{BACKEND_URL}/plugins")
            
            if response.status_code == 200:
                plugins = response.json()
                
                # Plugins that should require database
                db_required_plugins = ["iksadmin", "rankscore", "vipcore", "weaponpaints"]
                # Plugins that should NOT require database
                no_db_plugins = ["metamod", "counterstrikesharp", "advertisement", "afkmanager"]
                
                errors = []
                
                for plugin in plugins:
                    name = plugin.get("name")
                    requires_db = plugin.get("requires_database", False)
                    
                    if name in db_required_plugins and not requires_db:
                        errors.append(f"{name} should require database but doesn't")
                    elif name in no_db_plugins and requires_db:
                        errors.append(f"{name} should not require database but does")
                
                if not errors:
                    self.log_test("Database Requirements", True, "All plugins have correct database requirements")
                else:
                    self.log_test("Database Requirements", False, f"Errors: {'; '.join(errors)}")
            else:
                self.log_test("Database Requirements", False, f"Failed to get plugins: {response.status_code}")
                
        except Exception as e:
            self.log_test("Database Requirements", False, f"Exception: {str(e)}")

    def test_different_game_modes(self):
        """Test build creation with different game modes"""
        game_modes = ["competitive", "casual", "gungame", "deathmatch"]
        
        for mode in game_modes:
            try:
                build_config = {
                    "server_name": f"Test {mode.title()} Server",
                    "max_players": 16,
                    "rcon_password": "test_rcon_pass",
                    "game_mode": mode,
                    "tickrate": 64,
                    "plugins": {"metamod": {"enabled": True}},
                    "database_config": {
                        "Host": "localhost",
                        "Port": "3306",
                        "User": "test_user",
                        "Password": "test_pass",
                        "Name": "test_db"
                    }
                }
                
                response = self.session.post(f"{BACKEND_URL}/build", json=build_config)
                
                if response.status_code == 200:
                    build_data = response.json()
                    if build_data.get("game_mode") == mode:
                        self.log_test(f"Game Mode: {mode}", True, f"Successfully created {mode} server build")
                    else:
                        self.log_test(f"Game Mode: {mode}", False, f"Game mode mismatch: expected {mode}, got {build_data.get('game_mode')}")
                else:
                    self.log_test(f"Game Mode: {mode}", False, f"Failed to create build: {response.status_code}")
                    
            except Exception as e:
                self.log_test(f"Game Mode: {mode}", False, f"Exception: {str(e)}")

    def test_plugin_configuration_templates(self):
        """Test that plugins have proper configuration templates"""
        try:
            response = self.session.get(f"{BACKEND_URL}/plugins")
            
            if response.status_code == 200:
                plugins = response.json()
                
                # Check specific plugins for expected config template fields
                template_checks = {
                    "iksadmin": ["Database", "Commands", "Immunity"],
                    "rankscore": ["Database", "PointsSystem"],
                    "vipcore": ["Database", "Groups"],
                    "weaponpaints": ["Database", "Website"],
                    "advertisement": ["Messages", "Interval"]
                }
                
                errors = []
                
                for plugin in plugins:
                    name = plugin.get("name")
                    if name in template_checks:
                        config_template = plugin.get("config_template", {})
                        expected_fields = template_checks[name]
                        
                        for field in expected_fields:
                            if field not in config_template:
                                errors.append(f"{name} missing {field} in config template")
                
                if not errors:
                    self.log_test("Plugin Config Templates", True, "All plugins have expected configuration templates")
                else:
                    self.log_test("Plugin Config Templates", False, f"Errors: {'; '.join(errors)}")
            else:
                self.log_test("Plugin Config Templates", False, f"Failed to get plugins: {response.status_code}")
                
        except Exception as e:
            self.log_test("Plugin Config Templates", False, f"Exception: {str(e)}")

    def test_build_zip_contents(self):
        """Test that downloaded ZIP contains expected files"""
        try:
            # Create a build first
            build_config = {
                "server_name": "ZIP Content Test Server",
                "max_players": 20,
                "rcon_password": "zip_test_rcon",
                "game_mode": "competitive",
                "plugins": {
                    "metamod": {"enabled": True},
                    "counterstrikesharp": {"enabled": True},
                    "advertisement": {
                        "enabled": True,
                        "messages": ["Test message"],
                        "interval": 120
                    }
                },
                "database_config": {
                    "Host": "localhost",
                    "Port": "3306",
                    "User": "zip_test_user",
                    "Password": "zip_test_pass",
                    "Name": "zip_test_db"
                }
            }
            
            create_response = self.session.post(f"{BACKEND_URL}/build", json=build_config)
            
            if create_response.status_code == 200:
                build_id = create_response.json()["id"]
                
                # Download the build
                download_response = self.session.get(f"{BACKEND_URL}/build/{build_id}/download")
                
                if download_response.status_code == 200:
                    # Analyze ZIP contents
                    zip_data = io.BytesIO(download_response.content)
                    
                    with zipfile.ZipFile(zip_data, 'r') as zip_file:
                        file_list = zip_file.namelist()
                        
                        # Check for expected files/directories
                        expected_paths = [
                            "cfg/server.cfg",
                            "addons/",
                            "addons/counterstrikesharp/",
                            "addons/metamod/"
                        ]
                        
                        missing_paths = []
                        for expected in expected_paths:
                            if not any(path.startswith(expected) for path in file_list):
                                missing_paths.append(expected)
                        
                        if not missing_paths:
                            # Check server.cfg content
                            try:
                                server_cfg_content = zip_file.read("cfg/server.cfg").decode('utf-8')
                                if "ZIP Content Test Server" in server_cfg_content:
                                    self.log_test("Build ZIP Contents", True, f"ZIP contains {len(file_list)} files with correct structure")
                                else:
                                    self.log_test("Build ZIP Contents", False, "server.cfg doesn't contain expected server name")
                            except:
                                self.log_test("Build ZIP Contents", False, "Could not read server.cfg from ZIP")
                        else:
                            self.log_test("Build ZIP Contents", False, f"Missing expected paths: {missing_paths}")
                else:
                    self.log_test("Build ZIP Contents", False, f"Failed to download build: {download_response.status_code}")
            else:
                self.log_test("Build ZIP Contents", False, f"Failed to create build: {create_response.status_code}")
                
        except Exception as e:
            self.log_test("Build ZIP Contents", False, f"Exception: {str(e)}")

    def test_tickrate_validation(self):
        """Test tickrate validation (should be between 64-128)"""
        test_cases = [
            (32, False, "Below minimum"),
            (64, True, "Minimum valid"),
            (128, True, "Maximum valid"),
            (256, False, "Above maximum")
        ]
        
        for tickrate, should_succeed, description in test_cases:
            try:
                build_config = {
                    "server_name": f"Tickrate Test {tickrate}",
                    "max_players": 16,
                    "rcon_password": "tickrate_test",
                    "game_mode": "competitive",
                    "tickrate": tickrate,
                    "plugins": {}
                }
                
                response = self.session.post(f"{BACKEND_URL}/build", json=build_config)
                
                if should_succeed:
                    if response.status_code == 200:
                        self.log_test(f"Tickrate {tickrate}", True, f"{description} - correctly accepted")
                    else:
                        self.log_test(f"Tickrate {tickrate}", False, f"{description} - should be accepted but got {response.status_code}")
                else:
                    if response.status_code == 422:
                        self.log_test(f"Tickrate {tickrate}", True, f"{description} - correctly rejected")
                    else:
                        self.log_test(f"Tickrate {tickrate}", False, f"{description} - should be rejected but got {response.status_code}")
                        
            except Exception as e:
                self.log_test(f"Tickrate {tickrate}", False, f"Exception: {str(e)}")

    def run_extended_tests(self):
        """Run all extended backend tests"""
        print("=" * 60)
        print("CS2 Server Builder Extended Backend Testing")
        print("=" * 60)
        print(f"Testing against: {BACKEND_URL}")
        print()
        
        # Plugin system tests
        self.test_plugin_categories()
        self.test_database_required_plugins()
        self.test_plugin_configuration_templates()
        
        # Build configuration tests
        self.test_different_game_modes()
        self.test_tickrate_validation()
        
        # Build generation tests
        self.test_build_zip_contents()
        
        # Summary
        print("=" * 60)
        print("EXTENDED TEST SUMMARY")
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
            print("🎉 All extended tests passed!")
        
        return passed == total

if __name__ == "__main__":
    tester = ExtendedCS2BackendTester()
    success = tester.run_extended_tests()
    sys.exit(0 if success else 1)