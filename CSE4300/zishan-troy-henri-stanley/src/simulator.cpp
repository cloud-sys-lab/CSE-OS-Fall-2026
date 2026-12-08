#include <vector>
#include <algorithm>
#include "process.h"
#include "scheduler.h"
#include "simulator.h"

int Simulator::tick(){
    // 1. Admit arrivals and check whether everything is finished.
    int done = 1;
    for(Process& p : processes_){
        if(p.getArrival() == time_){
            p.setState(State::Ready);
            ready_.push_back(&p);
        }
        if(p.getRemaining() != 0){
            done = false;
        }
    }
    if(running_ == nullptr && done){
        return 1;
    }

    // 2. Round Robin: if the running process used up its slice, send it to the
    //    back of the queue (after any arrivals admitted above).
    int slice = sched_.timeSlice();
    if(running_ != nullptr && slice > 0 && quantumUsed_ >= slice){
        running_->setState(State::Ready);
        ready_.push_back(running_);
        running_ = nullptr;
    }

    // 3. Choose who runs this tick.
    Process* next = sched_.pickNext(ready_);
    if(next != nullptr && (running_ == nullptr || sched_.shouldPreempt(running_, next))){
        if(running_ != nullptr){ // preempted (e.g. SRTCF)
            running_->setState(State::Ready);
            ready_.push_back(running_);
        }
        running_ = next;
        running_->setState(State::Running);
        ready_.erase(std::remove(ready_.begin(), ready_.end(), next), ready_.end());
        quantumUsed_ = 0;
    }

    if(running_ != nullptr && running_->getStart() == -1){
        running_->setStart(time_);
    }
    timeline_.push_back(running_ ? running_->getPid() : -1);

    // 4. Execute one unit of time.
    time_++;
    if(running_ != nullptr){
        running_->setRemaining(running_->getRemaining() - 1);
        quantumUsed_++;
        if(running_->getRemaining() == 0){
            running_->setState(State::Done);
            running_->setEnd(time_);
            running_ = nullptr;
            quantumUsed_ = 0;
        }
    }

    return 0;
}
