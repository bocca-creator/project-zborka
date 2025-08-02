import React, { useState, useEffect } from 'react';
import axios from 'axios';
import ServerConfiguration from './ServerConfiguration';
import PluginConfiguration from './PluginConfiguration';
import DatabaseConfiguration from './DatabaseConfiguration';
import BuildDownloader from './BuildDownloader';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const CS2ServerBuilder = () => {
  const [currentStep, setCurrentStep] = useState(1);
  const [buildConfig, setBuildConfig] = useState({
    server_name: 'Мій CS2 Сервер',
    max_players: 16,
    password: '',
    rcon_password: '',
    game_mode: 'competitive',
    tickrate: 64,
    friendly_fire: false,
    auto_balance: true,
    plugins: {},
    database_config: null
  });
  const [availablePlugins, setAvailablePlugins] = useState([]);
  const [buildId, setBuildId] = useState(null);
  const [isBuilding, setIsBuilding] = useState(false);

  useEffect(() => {
    fetchAvailablePlugins();
  }, []);

  const fetchAvailablePlugins = async () => {
    try {
      const response = await axios.get(`${API}/plugins`);
      setAvailablePlugins(response.data);
      
      // Initialize plugin configs
      const initialPlugins = {};
      response.data.forEach(plugin => {
        initialPlugins[plugin.name] = {
          enabled: plugin.name === 'metamod' || plugin.name === 'counterstrikesharp' ? true : false,
          config: plugin.config_template || {}
        };
      });
      setBuildConfig(prev => ({ ...prev, plugins: initialPlugins }));
    } catch (error) {
      console.error('Error fetching plugins:', error);
    }
  };

  const updateBuildConfig = (updates) => {
    setBuildConfig(prev => ({ ...prev, ...updates }));
  };

  const updatePluginConfig = (pluginName, config) => {
    setBuildConfig(prev => ({
      ...prev,
      plugins: {
        ...prev.plugins,
        [pluginName]: {
          ...prev.plugins[pluginName],
          ...config
        }
      }
    }));
  };

  const createBuild = async () => {
    setIsBuilding(true);
    try {
      const response = await axios.post(`${API}/build`, buildConfig);
      setBuildId(response.data.id);
      setCurrentStep(4);
    } catch (error) {
      console.error('Error creating build:', error);
      alert('Помилка при створенні збірки: ' + (error.response?.data?.detail || error.message));
    } finally {
      setIsBuilding(false);
    }
  };

  const steps = [
    { number: 1, title: 'Налаштування сервера', icon: '⚙️' },
    { number: 2, title: 'Вибір плагінів', icon: '🔌' },
    { number: 3, title: 'База даних', icon: '💾' },
    { number: 4, title: 'Завантаження', icon: '📦' }
  ];

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-900 via-blue-900 to-gray-900">
      {/* Header */}
      <div className="bg-black/20 backdrop-blur-sm border-b border-blue-500/20">
        <div className="max-w-7xl mx-auto px-4 py-6">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-white flex items-center gap-3">
                🎮 CS2 Server Builder
              </h1>
              <p className="text-blue-200 mt-2">
                Створюйте та налаштовуйте збірки CS2 серверів з плагінами
              </p>
            </div>
            <div className="text-blue-200 text-right">
              <div className="text-sm">Крок {currentStep} з 4</div>
              <div className="text-xs opacity-75">Конфігуратор збірки</div>
            </div>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 py-8">
        {/* Progress Steps */}
        <div className="mb-8">
          <div className="flex items-center justify-between mb-6">
            {steps.map((step, index) => (
              <React.Fragment key={step.number}>
                <div className="flex flex-col items-center">
                  <div className={`w-12 h-12 rounded-full flex items-center justify-center text-xl font-bold transition-all duration-300 ${
                    currentStep >= step.number
                      ? 'bg-blue-600 text-white shadow-lg shadow-blue-500/50'
                      : 'bg-gray-700 text-gray-400'
                  }`}>
                    {step.icon}
                  </div>
                  <div className={`mt-2 text-sm font-medium transition-colors duration-300 ${
                    currentStep >= step.number ? 'text-blue-300' : 'text-gray-500'
                  }`}>
                    {step.title}
                  </div>
                </div>
                {index < steps.length - 1 && (
                  <div className={`flex-1 h-px mx-4 transition-colors duration-300 ${
                    currentStep > step.number ? 'bg-blue-500' : 'bg-gray-700'
                  }`} />
                )}
              </React.Fragment>
            ))}
          </div>
        </div>

        {/* Step Content */}
        <div className="bg-gray-800/50 backdrop-blur-sm rounded-xl border border-gray-700 p-8">
          {currentStep === 1 && (
            <ServerConfiguration 
              config={buildConfig}
              onUpdate={updateBuildConfig}
              onNext={() => setCurrentStep(2)}
            />
          )}

          {currentStep === 2 && (
            <PluginConfiguration 
              plugins={availablePlugins}
              config={buildConfig.plugins}
              onUpdate={updatePluginConfig}
              onNext={() => setCurrentStep(3)}
              onBack={() => setCurrentStep(1)}
            />
          )}

          {currentStep === 3 && (
            <DatabaseConfiguration 
              config={buildConfig.database_config}
              onUpdate={(dbConfig) => updateBuildConfig({ database_config: dbConfig })}
              onNext={createBuild}
              onBack={() => setCurrentStep(2)}
              isBuilding={isBuilding}
            />
          )}

          {currentStep === 4 && buildId && (
            <BuildDownloader 
              buildId={buildId}
              buildConfig={buildConfig}
              onStartNew={() => {
                setBuildId(null);
                setCurrentStep(1);
                // Reset config
                setBuildConfig({
                  server_name: 'Мій CS2 Сервер',
                  max_players: 16,
                  password: '',
                  rcon_password: '',
                  game_mode: 'competitive',
                  tickrate: 64,
                  friendly_fire: false,
                  auto_balance: true,
                  plugins: {},
                  database_config: null
                });
                fetchAvailablePlugins();
              }}
            />
          )}
        </div>

        {/* Footer */}
        <div className="mt-8 text-center text-gray-400 text-sm">
          <p>💡 CS2 Server Builder - Створено для спільноти Counter-Strike 2</p>
          <p className="mt-1">Підтримує найпопулярніші плагіни та конфігурації</p>
        </div>
      </div>
    </div>
  );
};

export default CS2ServerBuilder;