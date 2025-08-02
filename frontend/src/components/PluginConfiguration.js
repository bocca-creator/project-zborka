import React, { useState } from 'react';

const PluginConfiguration = ({ plugins, config, onUpdate, onNext, onBack }) => {
  const [selectedPlugin, setSelectedPlugin] = useState(null);

  const categoryIcons = {
    framework: '🔧',
    administration: '👮',
    statistics: '📊', 
    vip: '💎',
    skins: '🎨',
    chat: '💬',
    moderation: '🛡️'
  };

  const categoryNames = {
    framework: 'Фреймворки',
    administration: 'Адміністрування',
    statistics: 'Статистика',
    vip: 'VIP система',
    skins: 'Скіни',
    chat: 'Чат',
    moderation: 'Модерація'
  };

  const groupedPlugins = plugins.reduce((acc, plugin) => {
    if (!acc[plugin.category]) {
      acc[plugin.category] = [];
    }
    acc[plugin.category].push(plugin);
    return acc;
  }, {});

  const togglePlugin = (pluginName) => {
    const currentConfig = config[pluginName] || {};
    onUpdate(pluginName, {
      ...currentConfig,
      enabled: !currentConfig.enabled
    });
  };

  const isFrameworkPlugin = (plugin) => {
    return plugin.name === 'metamod' || plugin.name === 'counterstrikesharp';
  };

  const getEnabledPluginsCount = () => {
    return Object.values(config).filter(p => p.enabled).length;
  };

  return (
    <div className="space-y-6">
      <div className="text-center mb-8">
        <h2 className="text-2xl font-bold text-white mb-2">🔌 Вибір плагінів</h2>
        <p className="text-gray-300">Оберіть плагіни для вашого сервера</p>
        <div className="mt-2 text-sm text-blue-300">
          Обрано: {getEnabledPluginsCount()} плагінів
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Plugin Categories */}
        <div className="lg:col-span-2 space-y-6">
          {Object.entries(groupedPlugins).map(([category, categoryPlugins]) => (
            <div key={category} className="bg-gray-700/30 rounded-lg p-6 border border-gray-600">
              <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
                <span className="text-2xl">{categoryIcons[category]}</span>
                {categoryNames[category] || category}
              </h3>
              
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {categoryPlugins.map(plugin => {
                  const pluginConfig = config[plugin.name] || {};
                  const isEnabled = pluginConfig.enabled || false;
                  const isRequired = isFrameworkPlugin(plugin);
                  
                  return (
                    <div
                      key={plugin.name}
                      className={`p-4 rounded-lg border-2 transition-all duration-200 cursor-pointer ${
                        isEnabled
                          ? 'border-blue-500 bg-blue-500/10 shadow-lg shadow-blue-500/20'
                          : 'border-gray-600 bg-gray-700/30 hover:border-gray-500'
                      } ${isRequired ? 'opacity-75' : ''}`}
                      onClick={() => !isRequired && togglePlugin(plugin.name)}
                    >
                      <div className="flex items-start justify-between mb-2">
                        <h4 className="font-medium text-white">{plugin.display_name}</h4>
                        {isRequired ? (
                          <span className="px-2 py-1 bg-yellow-600 text-yellow-100 text-xs rounded font-medium">
                            Обов'язковий
                          </span>
                        ) : (
                          <div className={`w-5 h-5 rounded border-2 flex items-center justify-center ${
                            isEnabled 
                              ? 'bg-blue-500 border-blue-500 text-white' 
                              : 'border-gray-500'
                          }`}>
                            {isEnabled && '✓'}
                          </div>
                        )}
                      </div>
                      
                      <p className="text-sm text-gray-300 mb-3">{plugin.description}</p>
                      
                      <div className="flex items-center justify-between">
                        {plugin.requires_database && (
                          <span className="px-2 py-1 bg-red-600/20 text-red-300 text-xs rounded">
                            Потребує БД
                          </span>
                        )}
                        
                        {isEnabled && Object.keys(plugin.config_template).length > 0 && (
                          <button
                            onClick={(e) => {
                              e.stopPropagation();
                              setSelectedPlugin(plugin);
                            }}
                            className="px-3 py-1 bg-gray-600 hover:bg-gray-500 text-white text-xs rounded transition-colors duration-200"
                          >
                            Налаштувати
                          </button>
                        )}
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          ))}
        </div>

        {/* Plugin Configuration Panel */}
        <div className="bg-gray-700/30 rounded-lg p-6 border border-gray-600">
          <h3 className="text-lg font-semibold text-white mb-4">⚙️ Налаштування</h3>
          
          {selectedPlugin ? (
            <div className="space-y-4">
              <div className="pb-4 border-b border-gray-600">
                <h4 className="font-medium text-white">{selectedPlugin.display_name}</h4>
                <p className="text-sm text-gray-300 mt-1">{selectedPlugin.description}</p>
              </div>
              
              {selectedPlugin.name === 'advertisement' && (
                <AdvertisementConfig 
                  config={config[selectedPlugin.name]?.config || {}}
                  onUpdate={(newConfig) => onUpdate(selectedPlugin.name, { 
                    ...config[selectedPlugin.name], 
                    config: newConfig 
                  })}
                />
              )}
              
              {selectedPlugin.name === 'rankscore' && (
                <RanksConfig 
                  config={config[selectedPlugin.name]?.config || {}}
                  onUpdate={(newConfig) => onUpdate(selectedPlugin.name, { 
                    ...config[selectedPlugin.name], 
                    config: newConfig 
                  })}
                />
              )}
              
              {selectedPlugin.name === 'afkmanager' && (
                <AFKManagerConfig 
                  config={config[selectedPlugin.name]?.config || {}}
                  onUpdate={(newConfig) => onUpdate(selectedPlugin.name, { 
                    ...config[selectedPlugin.name], 
                    config: newConfig 
                  })}
                />
              )}
              
              <button
                onClick={() => setSelectedPlugin(null)}
                className="w-full px-4 py-2 bg-gray-600 hover:bg-gray-500 text-white text-sm rounded transition-colors duration-200"
              >
                Закрити
              </button>
            </div>
          ) : (
            <p className="text-gray-400 text-sm">
              Оберіть плагін для налаштування його параметрів
            </p>
          )}
        </div>
      </div>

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
          className="px-8 py-3 bg-blue-600 hover:bg-blue-700 text-white rounded-lg font-medium shadow-lg shadow-blue-500/25 transition-all duration-200"
        >
          Далі: База даних →
        </button>
      </div>
    </div>
  );
};

// Plugin-specific configuration components
const AdvertisementConfig = ({ config, onUpdate }) => {
  const messages = config.messages || ['Ласкаво просимо на сервер!'];
  
  const addMessage = () => {
    onUpdate({ ...config, messages: [...messages, ''] });
  };
  
  const updateMessage = (index, message) => {
    const newMessages = [...messages];
    newMessages[index] = message;
    onUpdate({ ...config, messages: newMessages });
  };
  
  const removeMessage = (index) => {
    onUpdate({ ...config, messages: messages.filter((_, i) => i !== index) });
  };
  
  return (
    <div className="space-y-4">
      <div>
        <label className="block text-sm font-medium text-gray-200 mb-2">
          Інтервал (секунди)
        </label>
        <input
          type="number"
          value={config.interval || 180}
          onChange={(e) => onUpdate({ ...config, interval: parseInt(e.target.value) })}
          className="w-full px-3 py-2 bg-gray-700 border border-gray-600 rounded text-white text-sm"
          min="30"
        />
      </div>
      
      <div>
        <label className="block text-sm font-medium text-gray-200 mb-2">
          Повідомлення
        </label>
        <div className="space-y-2">
          {messages.map((message, index) => (
            <div key={index} className="flex gap-2">
              <input
                type="text"
                value={message}
                onChange={(e) => updateMessage(index, e.target.value)}
                className="flex-1 px-3 py-2 bg-gray-700 border border-gray-600 rounded text-white text-sm"
                placeholder="Текст повідомлення"
              />
              <button
                onClick={() => removeMessage(index)}
                className="px-2 py-2 bg-red-600 hover:bg-red-700 text-white rounded text-sm"
              >
                ×
              </button>
            </div>
          ))}
        </div>
        <button
          onClick={addMessage}
          className="mt-2 px-3 py-1 bg-green-600 hover:bg-green-700 text-white text-sm rounded"
        >
          + Додати
        </button>
      </div>
    </div>
  );
};

const RanksConfig = ({ config, onUpdate }) => {
  return (
    <div className="space-y-4">
      <div>
        <label className="block text-sm font-medium text-gray-200 mb-2">
          Очки за вбивство
        </label>
        <input
          type="number"
          value={config.kill_points || 2}
          onChange={(e) => onUpdate({ 
            ...config, 
            points_system: { 
              ...config.points_system, 
              KillPoints: parseInt(e.target.value) 
            }
          })}
          className="w-full px-3 py-2 bg-gray-700 border border-gray-600 rounded text-white text-sm"
        />
      </div>
      
      <div>
        <label className="block text-sm font-medium text-gray-200 mb-2">
          Очки за смерть
        </label>
        <input
          type="number"
          value={config.death_points || -1}
          onChange={(e) => onUpdate({ 
            ...config, 
            points_system: { 
              ...config.points_system, 
              DeathPoints: parseInt(e.target.value) 
            }
          })}
          className="w-full px-3 py-2 bg-gray-700 border border-gray-600 rounded text-white text-sm"
        />
      </div>
    </div>
  );
};

const AFKManagerConfig = ({ config, onUpdate }) => {
  return (
    <div className="space-y-4">
      <div>
        <label className="block text-sm font-medium text-gray-200 mb-2">
          Максимальний час AFK (секунди)
        </label>
        <input
          type="number"
          value={config.MaxAFKTime || 120}
          onChange={(e) => onUpdate({ ...config, MaxAFKTime: parseInt(e.target.value) })}
          className="w-full px-3 py-2 bg-gray-700 border border-gray-600 rounded text-white text-sm"
          min="30"
        />
      </div>
      
      <div>
        <label className="flex items-center space-x-2 cursor-pointer">
          <input
            type="checkbox"
            checked={config.KickAFK || true}
            onChange={(e) => onUpdate({ ...config, KickAFK: e.target.checked })}
            className="w-4 h-4 text-blue-600 bg-gray-700 border-gray-600 rounded"
          />
          <span className="text-sm text-gray-200">Кікати AFK гравців</span>
        </label>
      </div>
    </div>
  );
};

export default PluginConfiguration;