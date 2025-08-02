import React, { useState } from 'react';

const DatabaseConfiguration = ({ config, onUpdate, onNext, onBack, isBuilding }) => {
  const [useDatabase, setUseDatabase] = useState(config !== null);
  
  const handleDatabaseToggle = (enabled) => {
    setUseDatabase(enabled);
    if (!enabled) {
      onUpdate(null);
    } else {
      onUpdate({
        Host: 'localhost',
        Port: 3306,
        User: 'cs2_user',
        Password: '',
        Name: 'cs2_server'
      });
    }
  };

  const updateDatabaseConfig = (field, value) => {
    onUpdate({
      ...config,
      [field]: value
    });
  };

  return (
    <div className="space-y-6">
      <div className="text-center mb-8">
        <h2 className="text-2xl font-bold text-white mb-2">💾 Конфігурація бази даних</h2>
        <p className="text-gray-300">
          Налаштуйте підключення до MySQL для плагінів статистики, VIP та скінів
        </p>
      </div>

      {/* Database Toggle */}
      <div className="bg-yellow-500/10 border border-yellow-500/30 rounded-lg p-6">
        <div className="flex items-start space-x-4">
          <div className="text-yellow-400 text-2xl">ℹ️</div>
          <div className="flex-1">
            <h3 className="text-lg font-medium text-yellow-200 mb-2">
              Використання бази даних
            </h3>
            <p className="text-yellow-100/80 text-sm mb-4">
              Деякі плагіни (статистика, VIP, скіни) потребують MySQL бази даних для збереження даних. 
              Ви можете пропустити цей крок, але відповідні плагіни працювати не будуть.
            </p>
            
            <div className="flex space-x-4">
              <button
                onClick={() => handleDatabaseToggle(true)}
                className={`px-4 py-2 rounded-lg font-medium transition-all duration-200 ${
                  useDatabase
                    ? 'bg-blue-600 text-white'
                    : 'bg-gray-600 hover:bg-gray-500 text-gray-200'
                }`}
              >
                Налаштувати БД
              </button>
              
              <button
                onClick={() => handleDatabaseToggle(false)}
                className={`px-4 py-2 rounded-lg font-medium transition-all duration-200 ${
                  !useDatabase
                    ? 'bg-red-600 text-white'
                    : 'bg-gray-600 hover:bg-gray-500 text-gray-200'
                }`}
              >
                Пропустити
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Database Configuration Form */}
      {useDatabase && (
        <div className="space-y-6">
          <div className="bg-gray-700/30 rounded-lg p-6 border border-gray-600">
            <h3 className="text-lg font-semibold text-white mb-4">🔧 Параметри підключення</h3>
            
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div className="space-y-2">
                <label className="block text-sm font-medium text-gray-200">
                  Хост сервера
                </label>
                <input
                  type="text"
                  value={config?.Host || 'localhost'}
                  onChange={(e) => updateDatabaseConfig('Host', e.target.value)}
                  className="w-full px-4 py-3 bg-gray-700 border border-gray-600 rounded-lg text-white placeholder-gray-400 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  placeholder="localhost або IP адреса"
                />
              </div>

              <div className="space-y-2">
                <label className="block text-sm font-medium text-gray-200">
                  Порт
                </label>
                <input
                  type="number"
                  value={config?.Port || 3306}
                  onChange={(e) => updateDatabaseConfig('Port', parseInt(e.target.value))}
                  className="w-full px-4 py-3 bg-gray-700 border border-gray-600 rounded-lg text-white focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  min="1"
                  max="65535"
                />
              </div>

              <div className="space-y-2">
                <label className="block text-sm font-medium text-gray-200">
                  Користувач
                </label>
                <input
                  type="text"
                  value={config?.User || 'cs2_user'}
                  onChange={(e) => updateDatabaseConfig('User', e.target.value)}
                  className="w-full px-4 py-3 bg-gray-700 border border-gray-600 rounded-lg text-white placeholder-gray-400 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  placeholder="Ім'я користувача БД"
                />
              </div>

              <div className="space-y-2">
                <label className="block text-sm font-medium text-gray-200">
                  Пароль
                </label>
                <input
                  type="password"
                  value={config?.Password || ''}
                  onChange={(e) => updateDatabaseConfig('Password', e.target.value)}
                  className="w-full px-4 py-3 bg-gray-700 border border-gray-600 rounded-lg text-white placeholder-gray-400 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  placeholder="Пароль від БД"
                />
              </div>

              <div className="md:col-span-2 space-y-2">
                <label className="block text-sm font-medium text-gray-200">
                  Назва бази даних
                </label>
                <input
                  type="text"
                  value={config?.Name || 'cs2_server'}
                  onChange={(e) => updateDatabaseConfig('Name', e.target.value)}
                  className="w-full px-4 py-3 bg-gray-700 border border-gray-600 rounded-lg text-white placeholder-gray-400 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  placeholder="Назва бази даних для сервера"
                />
              </div>
            </div>
          </div>

          {/* Database Info */}
          <div className="bg-blue-500/10 border border-blue-500/30 rounded-lg p-6">
            <h3 className="text-lg font-medium text-blue-200 mb-3 flex items-center gap-2">
              📋 Інструкції з налаштування
            </h3>
            
            <div className="space-y-3 text-sm text-blue-100/80">
              <div className="flex items-start gap-2">
                <span className="text-blue-300 font-medium">1.</span>
                <span>
                  Створіть MySQL базу даних з назвою, яку ви вказали вище
                </span>
              </div>
              
              <div className="flex items-start gap-2">
                <span className="text-blue-300 font-medium">2.</span>
                <span>
                  Створіть користувача з правами доступу до цієї бази даних
                </span>
              </div>
              
              <div className="flex items-start gap-2">
                <span className="text-blue-300 font-medium">3.</span>
                <span>
                  Плагіни автоматично створять необхідні таблиці при першому запуску
                </span>
              </div>
            </div>
            
            <div className="mt-4 p-3 bg-gray-800 rounded border border-gray-600">
              <div className="text-xs text-gray-300 font-mono">
                CREATE DATABASE {config?.Name || 'cs2_server'};<br/>
                CREATE USER '{config?.User || 'cs2_user'}'@'localhost' IDENTIFIED BY 'your_password';<br/>
                GRANT ALL PRIVILEGES ON {config?.Name || 'cs2_server'}.* TO '{config?.User || 'cs2_user'}'@'localhost';
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Navigation */}
      <div className="flex justify-between pt-6">
        <button
          onClick={onBack}
          className="px-8 py-3 bg-gray-600 hover:bg-gray-700 text-white rounded-lg font-medium transition-all duration-200"
        >
          ← Назад
        </button>
        
        <button
          onClick={onNext}
          disabled={isBuilding}
          className={`px-8 py-3 rounded-lg font-medium transition-all duration-200 ${
            isBuilding
              ? 'bg-gray-600 text-gray-400 cursor-not-allowed'
              : 'bg-green-600 hover:bg-green-700 text-white shadow-lg shadow-green-500/25'
          }`}
        >
          {isBuilding ? (
            <span className="flex items-center gap-2">
              <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
              Створюю збірку...
            </span>
          ) : (
            'Створити збірку →'
          )}
        </button>
      </div>
    </div>
  );
};

export default DatabaseConfiguration;