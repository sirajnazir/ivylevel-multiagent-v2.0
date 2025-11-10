'use client';

/**
 * SettingsPanel Component
 *
 * User preferences and application settings.
 * Part of Phase 6: Advanced Features
 *
 * Features:
 * - Notification preferences
 * - Display settings
 * - Privacy controls
 * - Agent preferences
 * - Integration settings
 * - Account management
 */

import React, { useState } from 'react';
import { Card, CardHeader, CardBody, Badge, Button, Input } from '../primitives';

export interface NotificationPreference {
  id: string;
  label: string;
  description: string;
  enabled: boolean;
  channels: {
    email: boolean;
    push: boolean;
    inApp: boolean;
  };
}

export interface DisplaySettings {
  theme: 'light' | 'dark' | 'auto';
  compactMode: boolean;
  showReasoning: boolean;
  animationsEnabled: boolean;
}

export interface AgentPreferences {
  defaultAgent: string;
  autoHandoffEnabled: boolean;
  collaborativeMode: boolean;
  agentPersonality: 'professional' | 'friendly' | 'concise';
}

export interface SettingsPanelProps {
  notificationPreferences?: NotificationPreference[];
  displaySettings?: DisplaySettings;
  agentPreferences?: AgentPreferences;
  onUpdateNotificationPreference?: (id: string, channels: NotificationPreference['channels']) => void;
  onUpdateDisplaySettings?: (settings: Partial<DisplaySettings>) => void;
  onUpdateAgentPreferences?: (preferences: Partial<AgentPreferences>) => void;
  onSave?: () => void;
  className?: string;
}

export const SettingsPanel: React.FC<SettingsPanelProps> = ({
  notificationPreferences = [],
  displaySettings,
  agentPreferences,
  onUpdateNotificationPreference,
  onUpdateDisplaySettings,
  onUpdateAgentPreferences,
  onSave,
  className = '',
}) => {
  const [activeSection, setActiveSection] = useState<'notifications' | 'display' | 'agents' | 'account'>('notifications');
  const [hasChanges, setHasChanges] = useState(false);

  const sections = [
    { id: 'notifications', label: 'Notifications', icon: '🔔' },
    { id: 'display', label: 'Display', icon: '🎨' },
    { id: 'agents', label: 'AI Agents', icon: '🤖' },
    { id: 'account', label: 'Account', icon: '👤' },
  ];

  const handleSave = () => {
    onSave?.();
    setHasChanges(false);
  };

  return (
    <div className={`${className}`}>
      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        {/* Sidebar Navigation */}
        <div className="space-y-2">
          {sections.map((section) => (
            <button
              key={section.id}
              onClick={() => setActiveSection(section.id as any)}
              className={`
                w-full text-left px-4 py-3 rounded-lg transition-colors
                ${
                  activeSection === section.id
                    ? 'bg-ivy-green text-white'
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }
              `}
            >
              <div className="flex items-center gap-3">
                <span className="text-xl">{section.icon}</span>
                <span className="font-medium">{section.label}</span>
              </div>
            </button>
          ))}

          {/* Save Button */}
          {hasChanges && (
            <Button variant="primary" fullWidth onClick={handleSave} className="mt-4">
              💾 Save Changes
            </Button>
          )}
        </div>

        {/* Content Area */}
        <div className="lg:col-span-3">
          {/* Notifications Section */}
          {activeSection === 'notifications' && (
            <Card variant="default">
              <CardHeader
                title="Notification Preferences"
                subtitle="Choose how and when you want to be notified"
              />
              <CardBody>
                <div className="space-y-4">
                  {notificationPreferences.map((pref) => (
                    <div key={pref.id} className="p-4 border border-border-light rounded-lg">
                      <div className="flex items-start justify-between mb-3">
                        <div>
                          <h4 className="font-medium text-gray-900">{pref.label}</h4>
                          <p className="text-sm text-gray-600">{pref.description}</p>
                        </div>
                        <label className="relative inline-flex items-center cursor-pointer">
                          <input
                            type="checkbox"
                            checked={pref.enabled}
                            onChange={(e) => {
                              setHasChanges(true);
                              // Handle enable/disable
                            }}
                            className="sr-only peer"
                          />
                          <div className="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-ivy-green-100 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-ivy-green" />
                        </label>
                      </div>

                      {pref.enabled && (
                        <div className="flex gap-4">
                          <label className="flex items-center gap-2 text-sm">
                            <input
                              type="checkbox"
                              checked={pref.channels.email}
                              onChange={(e) => {
                                setHasChanges(true);
                                onUpdateNotificationPreference?.(pref.id, {
                                  ...pref.channels,
                                  email: e.target.checked,
                                });
                              }}
                              className="rounded border-gray-300 text-ivy-green focus:ring-ivy-green"
                            />
                            📧 Email
                          </label>
                          <label className="flex items-center gap-2 text-sm">
                            <input
                              type="checkbox"
                              checked={pref.channels.push}
                              onChange={(e) => {
                                setHasChanges(true);
                                onUpdateNotificationPreference?.(pref.id, {
                                  ...pref.channels,
                                  push: e.target.checked,
                                });
                              }}
                              className="rounded border-gray-300 text-ivy-green focus:ring-ivy-green"
                            />
                            📱 Push
                          </label>
                          <label className="flex items-center gap-2 text-sm">
                            <input
                              type="checkbox"
                              checked={pref.channels.inApp}
                              onChange={(e) => {
                                setHasChanges(true);
                                onUpdateNotificationPreference?.(pref.id, {
                                  ...pref.channels,
                                  inApp: e.target.checked,
                                });
                              }}
                              className="rounded border-gray-300 text-ivy-green focus:ring-ivy-green"
                            />
                            🔔 In-App
                          </label>
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </CardBody>
            </Card>
          )}

          {/* Display Section */}
          {activeSection === 'display' && displaySettings && (
            <Card variant="default">
              <CardHeader
                title="Display Settings"
                subtitle="Customize how the application looks"
              />
              <CardBody>
                <div className="space-y-6">
                  {/* Theme */}
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Theme</label>
                    <div className="grid grid-cols-3 gap-3">
                      {(['light', 'dark', 'auto'] as const).map((theme) => (
                        <button
                          key={theme}
                          onClick={() => {
                            setHasChanges(true);
                            onUpdateDisplaySettings?.({ theme });
                          }}
                          className={`
                            p-4 rounded-lg border-2 transition-colors
                            ${
                              displaySettings.theme === theme
                                ? 'border-ivy-green bg-ivy-green-50'
                                : 'border-gray-200 hover:border-gray-300'
                            }
                          `}
                        >
                          <div className="text-2xl mb-2">
                            {theme === 'light' && '☀️'}
                            {theme === 'dark' && '🌙'}
                            {theme === 'auto' && '🔄'}
                          </div>
                          <div className="text-sm font-medium capitalize">{theme}</div>
                        </button>
                      ))}
                    </div>
                  </div>

                  {/* Other Display Options */}
                  <div className="space-y-3">
                    <label className="flex items-center justify-between p-3 border border-border-light rounded-lg">
                      <div>
                        <div className="font-medium text-gray-900">Compact Mode</div>
                        <div className="text-sm text-gray-600">Reduce spacing and use smaller components</div>
                      </div>
                      <input
                        type="checkbox"
                        checked={displaySettings.compactMode}
                        onChange={(e) => {
                          setHasChanges(true);
                          onUpdateDisplaySettings?.({ compactMode: e.target.checked });
                        }}
                        className="w-11 h-6 bg-gray-200 rounded-full peer"
                      />
                    </label>

                    <label className="flex items-center justify-between p-3 border border-border-light rounded-lg">
                      <div>
                        <div className="font-medium text-gray-900">Show AI Reasoning</div>
                        <div className="text-sm text-gray-600">Display AI thought process in conversations</div>
                      </div>
                      <input
                        type="checkbox"
                        checked={displaySettings.showReasoning}
                        onChange={(e) => {
                          setHasChanges(true);
                          onUpdateDisplaySettings?.({ showReasoning: e.target.checked });
                        }}
                        className="w-11 h-6 bg-gray-200 rounded-full peer"
                      />
                    </label>

                    <label className="flex items-center justify-between p-3 border border-border-light rounded-lg">
                      <div>
                        <div className="font-medium text-gray-900">Enable Animations</div>
                        <div className="text-sm text-gray-600">Show smooth transitions and effects</div>
                      </div>
                      <input
                        type="checkbox"
                        checked={displaySettings.animationsEnabled}
                        onChange={(e) => {
                          setHasChanges(true);
                          onUpdateDisplaySettings?.({ animationsEnabled: e.target.checked });
                        }}
                        className="w-11 h-6 bg-gray-200 rounded-full peer"
                      />
                    </label>
                  </div>
                </div>
              </CardBody>
            </Card>
          )}

          {/* AI Agents Section */}
          {activeSection === 'agents' && agentPreferences && (
            <Card variant="default">
              <CardHeader
                title="AI Agent Preferences"
                subtitle="Customize how AI agents interact with you"
              />
              <CardBody>
                <div className="space-y-6">
                  {/* Default Agent */}
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Default Agent</label>
                    <select
                      value={agentPreferences.defaultAgent}
                      onChange={(e) => {
                        setHasChanges(true);
                        onUpdateAgentPreferences?.({ defaultAgent: e.target.value });
                      }}
                      className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-ivy-green focus:border-transparent"
                    >
                      <option value="assessment">Assessment Agent</option>
                      <option value="gameplan">GamePlan Agent</option>
                      <option value="execution">Execution Agent</option>
                    </select>
                  </div>

                  {/* Agent Personality */}
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Agent Personality</label>
                    <div className="grid grid-cols-3 gap-3">
                      {(['professional', 'friendly', 'concise'] as const).map((personality) => (
                        <button
                          key={personality}
                          onClick={() => {
                            setHasChanges(true);
                            onUpdateAgentPreferences?.({ agentPersonality: personality });
                          }}
                          className={`
                            p-3 rounded-lg border-2 transition-colors
                            ${
                              agentPreferences.agentPersonality === personality
                                ? 'border-ivy-green bg-ivy-green-50'
                                : 'border-gray-200 hover:border-gray-300'
                            }
                          `}
                        >
                          <div className="text-sm font-medium capitalize">{personality}</div>
                        </button>
                      ))}
                    </div>
                  </div>

                  {/* Agent Options */}
                  <div className="space-y-3">
                    <label className="flex items-center justify-between p-3 border border-border-light rounded-lg">
                      <div>
                        <div className="font-medium text-gray-900">Auto-Handoff</div>
                        <div className="text-sm text-gray-600">Let agents automatically hand off to specialists</div>
                      </div>
                      <input
                        type="checkbox"
                        checked={agentPreferences.autoHandoffEnabled}
                        onChange={(e) => {
                          setHasChanges(true);
                          onUpdateAgentPreferences?.({ autoHandoffEnabled: e.target.checked });
                        }}
                        className="w-11 h-6 bg-gray-200 rounded-full peer"
                      />
                    </label>

                    <label className="flex items-center justify-between p-3 border border-border-light rounded-lg">
                      <div>
                        <div className="font-medium text-gray-900">Collaborative Mode</div>
                        <div className="text-sm text-gray-600">Allow multiple agents to work together</div>
                      </div>
                      <input
                        type="checkbox"
                        checked={agentPreferences.collaborativeMode}
                        onChange={(e) => {
                          setHasChanges(true);
                          onUpdateAgentPreferences?.({ collaborativeMode: e.target.checked });
                        }}
                        className="w-11 h-6 bg-gray-200 rounded-full peer"
                      />
                    </label>
                  </div>
                </div>
              </CardBody>
            </Card>
          )}

          {/* Account Section */}
          {activeSection === 'account' && (
            <Card variant="default">
              <CardHeader
                title="Account Settings"
                subtitle="Manage your account and profile"
              />
              <CardBody>
                <div className="space-y-6">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Email Address</label>
                    <Input type="email" defaultValue="student@example.com" disabled />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">Student ID</label>
                    <Input defaultValue="new-huda" disabled />
                  </div>

                  <div className="pt-4 border-t border-border-light">
                    <h4 className="font-medium text-gray-900 mb-4">Danger Zone</h4>
                    <div className="space-y-3">
                      <Button variant="outline" fullWidth>
                        Export My Data
                      </Button>
                      <Button variant="danger" fullWidth>
                        Delete Account
                      </Button>
                    </div>
                  </div>
                </div>
              </CardBody>
            </Card>
          )}
        </div>
      </div>
    </div>
  );
};

export default SettingsPanel;
