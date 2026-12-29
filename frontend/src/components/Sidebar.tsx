import { Upload, Layers, Settings, Cpu, FileBox, Brain } from 'lucide-react';
import clsx from 'clsx';

interface SidebarProps {
  activePanel: 'upload' | 'jobs' | 'models' | 'hardware' | 'settings';
  onPanelChange: (panel: 'upload' | 'jobs' | 'models' | 'hardware' | 'settings') => void;
}

export function Sidebar({ activePanel, onPanelChange }: SidebarProps) {
  const buttons = [
    { id: 'upload' as const, icon: Upload, label: 'Oluştur' },
    { id: 'jobs' as const, icon: Layers, label: 'İşler' },
    { id: 'models' as const, icon: Brain, label: 'Modeller' },
    { id: 'hardware' as const, icon: Cpu, label: 'Donanım' },
  ];

  return (
    <div className="w-16 bg-gray-800 border-r border-gray-700 flex flex-col items-center py-4 gap-2">
      {/* Logo */}
      <div className="mb-4 p-2">
        <FileBox className="w-8 h-8 text-primary-500" />
      </div>

      {/* Navigation Buttons */}
      {buttons.map((button) => (
        <button
          key={button.id}
          onClick={() => onPanelChange(button.id)}
          className={clsx(
            'w-12 h-12 rounded-lg flex items-center justify-center transition-colors relative group',
            activePanel === button.id
              ? 'bg-primary-600 text-white'
              : 'text-gray-400 hover:bg-gray-700 hover:text-white'
          )}
          title={button.label}
        >
          <button.icon className="w-6 h-6" />
          
          {/* Tooltip */}
          <span className="absolute left-full ml-2 px-2 py-1 bg-gray-700 text-white text-xs rounded opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none whitespace-nowrap">
            {button.label}
          </span>
        </button>
      ))}

      {/* Settings at bottom */}
      <div className="mt-auto">
        <button
          onClick={() => onPanelChange('settings')}
          className={clsx(
            'w-12 h-12 rounded-lg flex items-center justify-center transition-colors relative group',
            activePanel === 'settings'
              ? 'bg-primary-600 text-white'
              : 'text-gray-400 hover:bg-gray-700 hover:text-white'
          )}
          title="Settings"
        >
          <Settings className="w-6 h-6" />
          
          {/* Tooltip */}
          <span className="absolute left-full ml-2 px-2 py-1 bg-gray-700 text-white text-xs rounded opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none whitespace-nowrap">
            Settings
          </span>
        </button>
      </div>
    </div>
  );
}
