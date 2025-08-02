import React from 'react';

const ServerConfiguration = ({ config, onUpdate, onNext }) => {
  const gameModes = [
    { value: 'competitive', label: 'Competitive (Змагальний)', icon: '🏆' },
    { value: 'casual', label: 'Casual (Казуальний)', icon: '🎮' },
    { value: 'gungame', label: 'Gun Game (Гонка на зброї)', icon: '🔫' },
    { value: 'deathmatch', label: 'Deathmatch (Поєдинок)', icon: '💀' },
    { value: 'surf', label: 'Surf (Серф)', icon: '🏄' },
    { value: 'zombie', label: 'Zombie (Зомбі)', icon: '🧟' }
  ];

  const tickrates = [
    { value: 64, label: '64 tick (Стандарт)' },
    { value: 128, label: '128 tick (Високий)' }
  ];

  const handleChange = (field, value) => {
    onUpdate({ [field]: value });
  };

  const isValid = () => {
    return config.server_name.trim() && config.rcon_password.trim();
  };

  return (
    <div className="space-y-6">
      <div className="text-center mb-8">
        <h2 className="text-2xl font-bold text-white mb-2">⚙️ Налаштування сервера</h2>
        <p className="text-gray-300">Основні параметри вашого CS2 сервера</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Server Name */}
        <div className="space-y-2">
          <label className="block text-sm font-medium text-gray-200">
            Назва сервера *
          </label>
          <input
            type="text"
            value={config.server_name}
            onChange={(e) => handleChange('server_name', e.target.value)}
            className="w-full px-4 py-3 bg-gray-700 border border-gray-600 rounded-lg text-white placeholder-gray-400 focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all duration-200"
            placeholder="Введіть назву сервера"
            maxLength={64}
          />
          <div className="text-xs text-gray-400">
            {config.server_name.length}/64 символів
          </div>
        </div>

        {/* Max Players */}
        <div className="space-y-2">
          <label className="block text-sm font-medium text-gray-200">
            Максимум гравців
          </label>
          <input
            type="number"
            value={config.max_players}
            onChange={(e) => handleChange('max_players', parseInt(e.target.value))}
            className="w-full px-4 py-3 bg-gray-700 border border-gray-600 rounded-lg text-white focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all duration-200"
            min="1"
            max="64"
          />
          <div className="text-xs text-gray-400">
            Від 1 до 64 гравців
          </div>
        </div>

        {/* Server Password */}
        <div className="space-y-2">
          <label className="block text-sm font-medium text-gray-200">
            Пароль сервера
          </label>
          <input
            type="password"
            value={config.password}
            onChange={(e) => handleChange('password', e.target.value)}
            className="w-full px-4 py-3 bg-gray-700 border border-gray-600 rounded-lg text-white placeholder-gray-400 focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all duration-200"
            placeholder="Залиште порожнім для відкритого сервера"
          />
          <div className="text-xs text-gray-400">
            Необов'язково - для приватного сервера
          </div>
        </div>

        {/* RCON Password */}
        <div className="space-y-2">
          <label className="block text-sm font-medium text-gray-200">
            RCON пароль *
          </label>
          <input
            type="password"
            value={config.rcon_password}
            onChange={(e) => handleChange('rcon_password', e.target.value)}
            className="w-full px-4 py-3 bg-gray-700 border border-gray-600 rounded-lg text-white placeholder-gray-400 focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all duration-200"
            placeholder="Надійний пароль для адміністрування"
          />
          <div className="text-xs text-gray-400">
            Обов'язково для управління сервером
          </div>
        </div>
      </div>

      {/* Game Mode */}
      <div className="space-y-2">
        <label className="block text-sm font-medium text-gray-200">
          Режим гри
        </label>
        <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
          {gameModes.map(mode => (
            <button
              key={mode.value}
              onClick={() => handleChange('game_mode', mode.value)}
              className={`p-4 rounded-lg border-2 transition-all duration-200 ${
                config.game_mode === mode.value
                  ? 'border-blue-500 bg-blue-500/20 text-blue-200'
                  : 'border-gray-600 bg-gray-700/50 text-gray-300 hover:border-gray-500'
              }`}
            >
              <div className="text-2xl mb-2">{mode.icon}</div>
              <div className="text-sm font-medium">{mode.label}</div>
            </button>
          ))}
        </div>
      </div>

      {/* Tickrate */}
      <div className="space-y-2">
        <label className="block text-sm font-medium text-gray-200">
          Tickrate сервера
        </label>
        <div className="grid grid-cols-2 gap-3">
          {tickrates.map(tick => (
            <button
              key={tick.value}
              onClick={() => handleChange('tickrate', tick.value)}
              className={`p-4 rounded-lg border-2 transition-all duration-200 ${
                config.tickrate === tick.value
                  ? 'border-blue-500 bg-blue-500/20 text-blue-200'
                  : 'border-gray-600 bg-gray-700/50 text-gray-300 hover:border-gray-500'
              }`}
            >
              <div className="font-medium">{tick.label}</div>
            </button>
          ))}
        </div>
      </div>

      {/* Additional Settings */}
      <div className="space-y-4">
        <h3 className="text-lg font-medium text-white">Додаткові налаштування</h3>
        
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <label className="flex items-center space-x-3 cursor-pointer">
            <input
              type="checkbox"
              checked={config.friendly_fire}
              onChange={(e) => handleChange('friendly_fire', e.target.checked)}
              className="w-5 h-5 text-blue-600 bg-gray-700 border-gray-600 rounded focus:ring-blue-500"
            />
            <div>
              <div className="text-white font-medium">Friendly Fire</div>
              <div className="text-sm text-gray-400">Дозволити поранення союзників</div>
            </div>
          </label>

          <label className="flex items-center space-x-3 cursor-pointer">
            <input
              type="checkbox"
              checked={config.auto_balance}
              onChange={(e) => handleChange('auto_balance', e.target.checked)}
              className="w-5 h-5 text-blue-600 bg-gray-700 border-gray-600 rounded focus:ring-blue-500"
            />
            <div>
              <div className="text-white font-medium">Auto Balance</div>
              <div className="text-sm text-gray-400">Автобалансування команд</div>
            </div>
          </label>
        </div>
      </div>

      {/* Next Button */}
      <div className="flex justify-end pt-6">
        <button
          onClick={onNext}
          disabled={!isValid()}
          className={`px-8 py-3 rounded-lg font-medium transition-all duration-200 ${
            isValid()
              ? 'bg-blue-600 hover:bg-blue-700 text-white shadow-lg shadow-blue-500/25'
              : 'bg-gray-600 text-gray-400 cursor-not-allowed'
          }`}
        >
          Далі: Вибір плагінів →
        </button>
      </div>
    </div>
  );
};

export default ServerConfiguration;