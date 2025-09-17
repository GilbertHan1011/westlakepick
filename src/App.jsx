import { useState, useEffect } from 'react'
import BattleView from './components/BattleView'
import WinnerView from './components/WinnerView'
import { useTournament } from './hooks/useTournament'
import facultyData from './data/faculty.json'
import './App.css'

function App() {
  const [isStarted, setIsStarted] = useState(false)
  const {
    currentBattle,
    winner,
    isComplete,
    battleHistory,
    rankings,
    selectWinner,
    resetTournament,
    getRoundStats
  } = useTournament(isStarted ? facultyData : [])

  const handleStartTournament = () => {
    setIsStarted(true)
  }

  const handleRestart = () => {
    resetTournament()
  }

  if (!isStarted) {
    return (
      <div className="app">
        <div className="start-screen">
          <div className="start-content">
            <h1 className="app-title">Westlake Faculty Tournament</h1>
            <h2 className="app-subtitle">2 Pick 1</h2>
            <p className="app-description">
              Welcome to the ultimate faculty showdown! Choose your favorite faculty member
              in head-to-head battles until only one champion remains.
            </p>
            <div className="tournament-info">
              <div className="info-item">
                <span className="info-number">{facultyData.length}</span>
                <span className="info-label">Faculty Members</span>
              </div>
              <div className="info-item">
                <span className="info-number">{facultyData.length - 1}</span>
                <span className="info-label">Total Battles</span>
              </div>
              <div className="info-item">
                <span className="info-number">{Math.ceil(Math.log2(facultyData.length))}</span>
                <span className="info-label">Tournament Rounds</span>
              </div>
            </div>
            <button className="start-button" onClick={handleStartTournament}>
              🏆 Start Tournament
            </button>
          </div>
        </div>
      </div>
    )
  }

  if (isComplete && winner) {
    return (
      <div className="app">
        <WinnerView
          winner={winner}
          battleHistory={battleHistory}
          rankings={rankings}
          onRestart={handleRestart}
        />
      </div>
    )
  }

  return (
    <div className="app">
      <BattleView
        battle={currentBattle}
        onSelectWinner={selectWinner}
        stats={getRoundStats()}
      />
    </div>
  )
}

export default App
