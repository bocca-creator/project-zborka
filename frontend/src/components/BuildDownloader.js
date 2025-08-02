import React, { useState } from 'react';
import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const BuildDownloader = ({ buildId, buildConfig, onStartNew }) => {
  const [isDownloading, setIsDownloading] = useState(false);

  const downloadBuild = async () => {
    setIsDownloading(true);
    try {
      const response = await axios.get(`${API}/build/${buildId}/download`, {
        responseType: 'blob'
      });
      
      // Create download link
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `cs2-build-${buildConfig.server_name.replace(/\s+/g, '-')}.zip`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);
    } catch (error) {
      console.error('Error downloading build:', error);
      alert('Помилка при завантаженні збірки: ' + (error.response?.data?.detail || error.message));
    } finally {
      setIsDownloading(false);
    }
  };

  const getEnabledPlugins = () => {
    return Object.entries(buildConfig.plugins)
      .filter(([_, config]) => config.enabled)
      .map(([name, _]) => name);
  };

  const pluginNames = {
    metamod: 'Metamod:Source',
    counterstrikesharp: 'CounterStrikeSharp',
    iksadmin: 'IksAdmin',
    rankscore: 'RanksCore',
    vipcore: 'VIPCore',
    weaponpaints: 'WeaponPaints',
    advertisement: 'Advertisement',
    afkmanager: 'AFK Manager'
  };

  return (
    <div className="space-y-6">
      <div className="text-center mb-8">
        <h2 className="text-2xl font-bold text-white mb-2">🎉 Збірка готова!</h2>
        <p className="text-gray-300">
          Ваша збірка CS2 сервера успішно створена і готова до завантаження
        </p>
      </div>

      {/* Success Animation */}
      <div className="text-center py-8">
        <div className="inline-flex items-center justify-center w-24 h-24 bg-green-600 rounded-full mb-4 animate-bounce">
          <span className="text-4xl text-white">✓</span>
        </div>
        <div className="text-green-300 font-medium text-lg">
          Збірка "{buildConfig.server_name}" створена!
        </div>
      </div>

      {/* Build Summary */}
      <div className="bg-gray-700/30 rounded-lg p-6 border border-gray-600">
        <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
          📋 Деталі збірки
        </h3>
        
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="space-y-3">
            <div className="flex justify-between">
              <span className="text-gray-300">Назва сервера:</span>
              <span className="text-white font-medium">{buildConfig.server_name}</span>
            </div>
            
            <div className="flex justify-between">
              <span className="text-gray-300">Максимум гравців:</span>
              <span className="text-white font-medium">{buildConfig.max_players}</span>
            </div>
            
            <div className="flex justify-between">
              <span className="text-gray-300">Режим гри:</span>
              <span className="text-white font-medium capitalize">{buildConfig.game_mode}</span>
            </div>
            
            <div className="flex justify-between">
              <span className="text-gray-300">Tickrate:</span>
              <span className="text-white font-medium">{buildConfig.tickrate}</span>
            </div>
          </div>
          
          <div className="space-y-3">
            <div className="flex justify-between">
              <span className="text-gray-300">Friendly Fire:</span>
              <span className={`font-medium ${buildConfig.friendly_fire ? 'text-red-300' : 'text-green-300'}`}>
                {buildConfig.friendly_fire ? 'Увімкнено' : 'Вимкнено'}
              </span>
            </div>
            
            <div className="flex justify-between">
              <span className="text-gray-300">Auto Balance:</span>
              <span className={`font-medium ${buildConfig.auto_balance ? 'text-green-300' : 'text-red-300'}`}>
                {buildConfig.auto_balance ? 'Увімкнено' : 'Вимкнено'}
              </span>
            </div>
            
            <div className="flex justify-between">
              <span className="text-gray-300">База даних:</span>
              <span className={`font-medium ${buildConfig.database_config ? 'text-green-300' : 'text-gray-400'}`}>
                {buildConfig.database_config ? 'Налаштовано' : 'Не використовується'}
              </span>
            </div>
            
            <div className="flex justify-between">
              <span className="text-gray-300">Плагінів:</span>
              <span className="text-blue-300 font-medium">{getEnabledPlugins().length}</span>
            </div>
          </div>
        </div>
      </div>

      {/* Enabled Plugins */}
      <div className="bg-gray-700/30 rounded-lg p-6 border border-gray-600">
        <h3 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
          🔌 Включені плагіни
        </h3>
        
        <div className="grid grid-cols-2 md:grid-cols-3 gap-2">
          {getEnabledPlugins().map(plugin => (
            <div key={plugin} className="px-3 py-2 bg-blue-600/20 border border-blue-500/30 rounded text-blue-200 text-sm text-center">
              {pluginNames[plugin] || plugin}
            </div>
          ))}
        </div>
      </div>

      {/* Installation Instructions */}
      <div className="bg-blue-500/10 border border-blue-500/30 rounded-lg p-6">
        <h3 className="text-lg font-medium text-blue-200 mb-4 flex items-center gap-2">
          📚 Інструкції з встановлення
        </h3>
        
        <div className="space-y-3 text-sm text-blue-100/80">
          <div className="flex items-start gap-2">
            <span className="text-blue-300 font-medium">1.</span>
            <span>
              Завантажте збірку, натиснувши кнопку нижче
            </span>
          </div>
          
          <div className="flex items-start gap-2">
            <span className="text-blue-300 font-medium">2.</span>
            <span>
              Розпакуйте архів до кореневої папки вашого CS2 сервера
            </span>
          </div>
          
          <div className="flex items-start gap-2">
            <span className="text-blue-300 font-medium">3.</span>
            <span>
              Відредагуйте конфігураційні файли згідно з вашими потребами
            </span>
          </div>
          
          <div className="flex items-start gap-2">
            <span className="text-blue-300 font-medium">4.</span>
            <span>
              {buildConfig.database_config 
                ? 'Налаштуйте MySQL базу даних для плагінів' 
                : 'Запустіть сервер і насолоджуйтесь грою!'}
            </span>
          </div>

          {buildConfig.database_config && (
            <div className="flex items-start gap-2">
              <span className="text-blue-300 font-medium">5.</span>
              <span>
                Запустіть сервер і насолоджуйтесь грою!
              </span>
            </div>
          )}
        </div>
      </div>

      {/* Download Actions */}
      <div className="flex flex-col sm:flex-row gap-4 justify-center">
        <button
          onClick={downloadBuild}
          disabled={isDownloading}
          className={`px-8 py-4 rounded-lg font-medium text-lg transition-all duration-200 ${
            isDownloading
              ? 'bg-gray-600 text-gray-400 cursor-not-allowed'
              : 'bg-green-600 hover:bg-green-700 text-white shadow-lg shadow-green-500/25 hover:scale-105'
          }`}
        >
          {isDownloading ? (
            <span className="flex items-center gap-3">
              <div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
              Завантажую...
            </span>
          ) : (
            <span className="flex items-center gap-3">
              📦 Завантажити збірку
            </span>
          )}
        </button>
        
        <button
          onClick={onStartNew}
          className="px-8 py-4 bg-blue-600 hover:bg-blue-700 text-white rounded-lg font-medium text-lg transition-all duration-200 hover:scale-105"
        >
          🔄 Створити нову збірку
        </button>
      </div>

      {/* Footer Note */}
      <div className="text-center text-gray-400 text-sm mt-8">
        <p>💡 Збірка містить усі необхідні файли та конфігурації</p>
        <p className="mt-1">Детальні інструкції знаходяться в README.md файлі збірки</p>
      </div>
    </div>
  );
};

export default BuildDownloader;