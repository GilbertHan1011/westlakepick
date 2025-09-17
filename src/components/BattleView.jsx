import Card from './Card';
import './BattleView.css';

export default function BattleView({ battle, onSelectWinner, stats }) {
  if (!battle) return null;

  const { pair } = battle;

  return (
    <div className="battle-view">
      <div className="battle-header">
        <h1>Choose Your Favorite Faculty</h1>
        <div className="battle-stats">
          <span>Round {stats.currentRound} of {stats.totalRounds}</span>
          <span>•</span>
          <span>{stats.remainingParticipants} participants remaining</span>
        </div>
      </div>

      <div className="battle-arena">
        <div className="battle-cards">
          {pair.map((faculty) => (
            <div key={faculty.id} className="battle-card-container">
              <Card
                faculty={faculty}
                onSelect={onSelectWinner}
              />
            </div>
          ))}
        </div>

        <div className="vs-divider">
          <span className="vs-text">VS</span>
        </div>
      </div>

      <div className="battle-instructions">
        <p>Click on the card of the faculty member you prefer to advance them to the next round!</p>
      </div>
    </div>
  );
}