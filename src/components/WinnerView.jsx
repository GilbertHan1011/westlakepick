import Card from './Card';
import './WinnerView.css';
import { getImagePath } from '../utils/paths';

export default function WinnerView({ winner, battleHistory, rankings, onRestart }) {
  return (
    <div className="winner-view">
      <div className="winner-announcement">
        <h1 className="winner-title">🎉 Tournament Champion! 🎉</h1>
        <p className="winner-subtitle">The faculty favorite has been decided!</p>
      </div>

      <div className="winner-card-container">
        <div className="winner-spotlight">
          <Card faculty={winner} disabled={true} />
        </div>
        <div className="winner-info">
          <h2>Congratulations to {winner.name}!</h2>
          <p className="winner-description">
            After {battleHistory.length} intense battles, <strong>{winner.name}</strong> from the{' '}
            <strong>{winner.department}</strong> has emerged as the community's favorite faculty member!
          </p>
        </div>
      </div>

      <div className="tournament-rankings">
        <h3>🏆 Tournament Rankings</h3>

        {rankings.top2.length > 0 && (
          <div className="ranking-section">
            <h4>🥇 Final 2</h4>
            <div className="ranking-list">
              {rankings.top2.map((faculty, index) => (
                <div key={faculty.id} className="ranking-item">
                  <div className="rank-badge">{index + 1}</div>
                  <div className="faculty-mini">
                    <img src={getImagePath(faculty.photo)} alt={faculty.name} />
                    <div>
                      <div className="faculty-name">{faculty.name}</div>
                      <div className="faculty-dept">{faculty.department}</div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {rankings.top4.length > 0 && (
          <div className="ranking-section">
            <h4>🥈 Semi-Finals (Top 4)</h4>
            <div className="ranking-list">
              {rankings.top4.map((faculty, index) => (
                <div key={faculty.id} className="ranking-item">
                  <div className="rank-badge">{index + 1}</div>
                  <div className="faculty-mini">
                    <img src={getImagePath(faculty.photo)} alt={faculty.name} />
                    <div>
                      <div className="faculty-name">{faculty.name}</div>
                      <div className="faculty-dept">{faculty.department}</div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {rankings.top8.length > 0 && (
          <div className="ranking-section">
            <h4>🥉 Quarter-Finals (Top 8)</h4>
            <div className="ranking-list">
              {rankings.top8.map((faculty, index) => (
                <div key={faculty.id} className="ranking-item">
                  <div className="rank-badge">{index + 1}</div>
                  <div className="faculty-mini">
                    <img src={getImagePath(faculty.photo)} alt={faculty.name} />
                    <div>
                      <div className="faculty-name">{faculty.name}</div>
                      <div className="faculty-dept">{faculty.department}</div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      <div className="tournament-summary">
        <h3>Tournament Summary</h3>
        <div className="summary-stats">
          <div className="stat-item">
            <span className="stat-number">{battleHistory.length}</span>
            <span className="stat-label">Total Battles</span>
          </div>
          <div className="stat-item">
            <span className="stat-number">{Math.ceil(Math.log2(battleHistory.length + 1))}</span>
            <span className="stat-label">Tournament Rounds</span>
          </div>
          <div className="stat-item">
            <span className="stat-number">{battleHistory.length + 1}</span>
            <span className="stat-label">Starting Participants</span>
          </div>
        </div>
      </div>

      <div className="battle-history">
        <h3>Battle History</h3>
        <div className="history-list">
          {battleHistory.map((battle, index) => (
            <div key={index} className="history-item">
              <div className="battle-info">
                <span className="round-label">Round {battle.round}</span>
                <span className="battle-result">
                  <strong>{battle.winner.name}</strong> defeated {battle.loser.name}
                </span>
              </div>
            </div>
          ))}
        </div>
      </div>

      <div className="winner-actions">
        <button className="restart-button" onClick={onRestart}>
          🔄 Start New Tournament
        </button>
      </div>
    </div>
  );
}